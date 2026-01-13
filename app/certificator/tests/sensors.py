"""Sensor test modules."""

import asyncio
import json

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class SensorsTempTest(BaseTest):
    """Temperature Sensors test."""
    
    TEST_ID = "sensors_temp"
    TEST_NAME = "Temperature Sensors"
    TEST_DESCRIPTION = "Read temperature sensors"
    TEST_CATEGORY = "sensors"
    TIMEOUT_SECONDS = 10
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if sensors command is available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "sensors",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "sensors not found"
            return True, "OK"
        except Exception:
            return False, "sensors not found"

    async def run(self) -> TestResult:
        """Run temperature sensors test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["sensors"]}
        metrics = {"temperatures": []}
        warnings = []
        errors = []
        
        try:
            cmd = ["sensors", "-j"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                try:
                    data = json.loads(stdout.decode())
                    for chip_name, chip_data in data.items():
                        for sensor_name, sensor_data in chip_data.items():
                            if isinstance(sensor_data, dict):
                                for key, value in sensor_data.items():
                                    if key.endswith("_input") and "temp" in sensor_name.lower():
                                        metrics["temperatures"].append({
                                            "label": f"{chip_name}/{sensor_name}",
                                            "current_celsius": value,
                                        })
                except json.JSONDecodeError:
                    pass
            
            status = TestStatus.PASS
            if not metrics["temperatures"]:
                warnings.append("No temperature sensors found")
            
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
                details=f"Found {len(metrics['temperatures'])} temperature sensor(s)"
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

