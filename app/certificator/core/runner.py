"""Test execution runner for Certificator."""

import asyncio
import importlib
from datetime import datetime, timezone
from typing import Any

import structlog

from ..tests.base import BaseTest, TestResult, TestStatus

log = structlog.get_logger()

# Test profiles define which tests to run
TEST_PROFILES = {
    "quick": {
        "profile_id": "quick",
        "profile_name": "Quick Test",
        "description": "Fast hardware verification (~5 minutes)",
        "estimated_duration_minutes": 5,
        "tests": [
            {"test_id": "cpu_info", "enabled": True},
            {"test_id": "cpu_stress_quick", "enabled": True, "params": {"duration": 30}},
            {"test_id": "ram_info", "enabled": True},
            {"test_id": "ram_quick", "enabled": True, "params": {"size_mb": 128}},
            {"test_id": "storage_smart", "enabled": True},
            {"test_id": "storage_info", "enabled": True},
            {"test_id": "network_info", "enabled": True},
            {"test_id": "network_link", "enabled": True},
            {"test_id": "usb_enumerate", "enabled": True},
        ],
    },
    "full": {
        "profile_id": "full",
        "profile_name": "Full Test",
        "description": "Comprehensive hardware testing (~30 minutes)",
        "estimated_duration_minutes": 30,
        "tests": [
            {"test_id": "cpu_info", "enabled": True},
            {"test_id": "cpu_stress_full", "enabled": True, "params": {"duration": 300}},
            {"test_id": "cpu_features", "enabled": True},
            {"test_id": "ram_info", "enabled": True},
            {"test_id": "ram_full", "enabled": True, "params": {"passes": 1}},
            {"test_id": "storage_smart", "enabled": True},
            {"test_id": "storage_info", "enabled": True},
            {"test_id": "storage_nvme", "enabled": True},
            {"test_id": "storage_surface", "enabled": True},
            {"test_id": "storage_perf", "enabled": True},
            {"test_id": "gpu_detect", "enabled": True},
            {"test_id": "gpu_vulkan", "enabled": True},
            {"test_id": "network_info", "enabled": True},
            {"test_id": "network_link", "enabled": True},
            {"test_id": "network_iperf", "enabled": True, "params": {"server": "auto"}},
            {"test_id": "usb_enumerate", "enabled": True},
            {"test_id": "battery_info", "enabled": True},
            {"test_id": "battery_health", "enabled": True},
            {"test_id": "sensors_temp", "enabled": True},
            {"test_id": "sensors_fan", "enabled": True},
        ],
    },
    "diag": {
        "profile_id": "diag",
        "profile_name": "Diagnostics Only",
        "description": "Inventory collection, no stress tests (~2 minutes)",
        "estimated_duration_minutes": 2,
        "tests": [
            {"test_id": "cpu_info", "enabled": True},
            {"test_id": "ram_info", "enabled": True},
            {"test_id": "storage_info", "enabled": True},
            {"test_id": "storage_smart", "enabled": True},
            {"test_id": "network_info", "enabled": True},
            {"test_id": "usb_enumerate", "enabled": True},
            {"test_id": "gpu_detect", "enabled": True},
            {"test_id": "battery_info", "enabled": True},
            {"test_id": "sensors_temp", "enabled": True},
        ],
    },
}

# Registry mapping test_id to test class
TEST_REGISTRY: dict[str, type[BaseTest]] = {}


def register_test(test_class: type[BaseTest]) -> type[BaseTest]:
    """Decorator to register a test class."""
    TEST_REGISTRY[test_class.TEST_ID] = test_class
    return test_class


def load_tests():
    """Load all test modules to populate the registry."""
    test_modules = [
        "certificator.tests.cpu",
        "certificator.tests.memory",
        "certificator.tests.storage",
        "certificator.tests.network",
        "certificator.tests.usb",
        "certificator.tests.gpu",
        "certificator.tests.battery",
        "certificator.tests.sensors",
    ]
    
    for module_name in test_modules:
        try:
            importlib.import_module(module_name)
        except ImportError as e:
            log.warning("Failed to load test module", module=module_name, error=str(e))


class TestRunner:
    """Executes tests according to a profile."""
    
    def __init__(self, config: dict[str, Any]):
        """Initialize the test runner.
        
        Args:
            config: Application configuration dictionary.
        """
        self.config = config
        self.profile_id = config.get("profile", "quick")
        self.profile = TEST_PROFILES.get(self.profile_id, TEST_PROFILES["quick"])
        self.results: list[dict[str, Any]] = []
        self.current_test: str | None = None
        self.progress_callback: callable | None = None
        
        # Load test modules
        load_tests()
    
    def set_progress_callback(self, callback: callable):
        """Set a callback for progress updates.
        
        Callback signature: callback(test_id: str, status: str, progress: float)
        """
        self.progress_callback = callback
    
    async def run_all(self) -> list[dict[str, Any]]:
        """Run all tests in the profile.
        
        Returns:
            List of test result dictionaries.
        """
        self.results = []
        tests = self.profile.get("tests", [])
        total_tests = len([t for t in tests if t.get("enabled", True)])
        completed = 0
        
        log.info(
            "Starting test run",
            profile=self.profile_id,
            total_tests=total_tests,
        )
        
        for test_config in tests:
            if not test_config.get("enabled", True):
                continue
            
            test_id = test_config["test_id"]
            params = test_config.get("params", {})
            
            self.current_test = test_id
            
            if self.progress_callback:
                progress = completed / total_tests
                self.progress_callback(test_id, "running", progress)
            
            result = await self.run_test(test_id, params)
            self.results.append(result)
            
            completed += 1
            
            if self.progress_callback:
                progress = completed / total_tests
                self.progress_callback(test_id, result["status"], progress)
            
            log.info(
                "Test completed",
                test_id=test_id,
                status=result["status"],
                duration=result.get("duration_seconds", 0),
            )
        
        self.current_test = None
        return self.results
    
    async def run_test(self, test_id: str, params: dict[str, Any] = None) -> dict[str, Any]:
        """Run a single test.
        
        Args:
            test_id: The test identifier.
            params: Optional test parameters.
            
        Returns:
            Test result dictionary.
        """
        params = params or {}
        
        # Get test class from registry
        test_class = TEST_REGISTRY.get(test_id)
        
        if not test_class:
            log.warning("Test not found in registry", test_id=test_id)
            return {
                "test_id": test_id,
                "test_name": test_id,
                "status": "SKIPPED",
                "duration_seconds": 0,
                "errors": [f"Test '{test_id}' not found in registry"],
                "started_at": datetime.now(timezone.utc).isoformat(),
                "ended_at": datetime.now(timezone.utc).isoformat(),
            }
        
        # Instantiate test
        test_instance = test_class(config=params)
        
        # Check prerequisites
        can_run, reason = await test_instance.check_prerequisites()
        if not can_run:
            log.info("Test skipped", test_id=test_id, reason=reason)
            return {
                "test_id": test_id,
                "test_name": test_instance.TEST_NAME,
                "status": "SKIPPED",
                "duration_seconds": 0,
                "warnings": [f"Prerequisites not met: {reason}"],
                "started_at": datetime.now(timezone.utc).isoformat(),
                "ended_at": datetime.now(timezone.utc).isoformat(),
            }
        
        # Run test with timeout
        started_at = datetime.now(timezone.utc)
        try:
            result = await asyncio.wait_for(
                test_instance.run(),
                timeout=test_instance.TIMEOUT_SECONDS,
            )
        except asyncio.TimeoutError:
            result = TestResult(
                test_id=test_id,
                test_name=test_instance.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=test_instance.TIMEOUT_SECONDS,
                errors=[f"Test timed out after {test_instance.TIMEOUT_SECONDS} seconds"],
            )
        except Exception as e:
            result = TestResult(
                test_id=test_id,
                test_name=test_instance.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=(datetime.now(timezone.utc) - started_at).total_seconds(),
                errors=[f"Test raised exception: {e}"],
            )
        
        ended_at = datetime.now(timezone.utc)
        
        # Convert TestResult to dict
        result_dict = {
            "test_id": result.test_id,
            "test_name": result.test_name,
            "test_version": getattr(test_instance, "TEST_VERSION", "1.0.0"),
            "status": result.status.value if isinstance(result.status, TestStatus) else result.status,
            "duration_seconds": result.duration_seconds,
            "started_at": started_at.isoformat(),
            "ended_at": ended_at.isoformat(),
            "metrics": result.metrics,
            "evidence": result.evidence,
            "warnings": result.warnings,
            "errors": result.errors,
            "details": result.details,
        }
        
        return result_dict
    
    def get_overall_status(self) -> str:
        """Calculate overall status from all results.
        
        Returns:
            Overall status string (PASS, FAIL, WARN, ERROR, INCOMPLETE).
        """
        if not self.results:
            return "INCOMPLETE"
        
        statuses = [r.get("status", "ERROR") for r in self.results]
        
        if "FAIL" in statuses or "ERROR" in statuses:
            return "FAIL"
        elif "WARN" in statuses:
            return "WARN"
        elif all(s in ("PASS", "SKIPPED") for s in statuses):
            return "PASS"
        else:
            return "INCOMPLETE"

