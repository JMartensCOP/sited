"""Battery test modules."""

import asyncio
from pathlib import Path

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class BatteryInfoTest(BaseTest):
    """Battery Information test."""
    
    TEST_ID = "battery_info"
    TEST_NAME = "Battery Information"
    TEST_DESCRIPTION = "Collect battery status if present"
    TEST_CATEGORY = "battery"
    TIMEOUT_SECONDS = 10
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if battery exists."""
        battery_path = Path("/sys/class/power_supply/BAT0")
        if not battery_path.exists():
            battery_path = Path("/sys/class/power_supply/BAT1")
        if not battery_path.exists():
            return False, "No battery detected"
        return True, "OK"

    async def run(self) -> TestResult:
        """Run battery info test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["/sys/class/power_supply"]}
        metrics = {}
        warnings = []
        errors = []
        
        try:
            # Find battery
            battery_path = Path("/sys/class/power_supply/BAT0")
            if not battery_path.exists():
                battery_path = Path("/sys/class/power_supply/BAT1")
            
            if not battery_path.exists():
                return TestResult(
                    test_id=self.TEST_ID,
                    test_name=self.TEST_NAME,
                    status=TestStatus.SKIPPED,
                    duration_seconds=time.time() - start,
                    metrics={},
                    evidence=evidence,
                    warnings=["No battery detected"],
                )
            
            # Read battery info
            sysfs_map = {
                "technology": "technology",
                "model_name": "model",
                "status": "state",
            }
            
            for sysfs_name, info_key in sysfs_map.items():
                file_path = battery_path / sysfs_name
                if file_path.exists():
                    try:
                        metrics[info_key] = file_path.read_text().strip()
                    except Exception:
                        pass
            
            # Get charge percentage
            now_path = battery_path / "energy_now"
            full_path = battery_path / "energy_full"
            
            if now_path.exists() and full_path.exists():
                try:
                    now = int(now_path.read_text().strip())
                    full = int(full_path.read_text().strip())
                    if full > 0:
                        metrics["charge_percent"] = round((now / full) * 100, 1)
                except Exception:
                    pass
            
            status = TestStatus.PASS
            duration = time.time() - start
            
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=status,
                duration_seconds=duration,
                metrics=metrics,
                evidence=evidence,
                warnings=warnings,
                errors=errors,
                details=f"Battery state: {metrics.get('state', 'Unknown')}"
            )
            
        except Exception as e:
            duration = time.time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=[str(e)],
                evidence=evidence,
            )

