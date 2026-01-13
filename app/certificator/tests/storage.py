"""Storage test modules."""

import asyncio
import json

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class StorageInfoTest(BaseTest):
    """Storage Information test."""
    
    TEST_ID = "storage_info"
    TEST_NAME = "Storage Information"
    TEST_DESCRIPTION = "Collect storage device information"
    TEST_CATEGORY = "storage"
    TIMEOUT_SECONDS = 60
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """lsblk is always available."""
        return True, "OK"

    async def run(self) -> TestResult:
        """Run storage info test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["lsblk"]}
        metrics = {"devices": []}
        warnings = []
        errors = []
        
        try:
            # Use lsblk for device info
            cmd = ["lsblk", "-J", "-o", "NAME,TYPE,SIZE,MODEL,SERIAL,TRAN"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                try:
                    data = json.loads(stdout.decode())
                    for device in data.get("blockdevices", []):
                        if device.get("type") == "disk":
                            metrics["devices"].append({
                                "name": device.get("name", ""),
                                "model": device.get("model", "Unknown"),
                                "serial": device.get("serial"),
                                "size": device.get("size", ""),
                                "bus": device.get("tran", "unknown"),
                            })
                except json.JSONDecodeError:
                    errors.append("Failed to parse lsblk output")
            else:
                errors.append(f"lsblk failed: {stderr.decode()}")
            
            status = TestStatus.PASS if not errors else TestStatus.FAIL
            if not metrics["devices"]:
                warnings.append("No storage devices found")
            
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
                details=f"Found {len(metrics['devices'])} storage device(s)"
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


@register_test
class StorageSMARTTest(BaseTest):
    """Storage SMART Health test."""
    
    TEST_ID = "storage_smart"
    TEST_NAME = "Storage SMART Health"
    TEST_DESCRIPTION = "Check SMART health status of storage devices"
    TEST_CATEGORY = "storage"
    TIMEOUT_SECONDS = 120
    REQUIRES_ROOT = True
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if smartctl is available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "smartctl",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "smartctl not found"
            return True, "OK"
        except Exception:
            return False, "smartctl not found"

    async def run(self) -> TestResult:
        """Run SMART test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["smartctl", "lsblk"]}
        metrics = {"devices": []}
        warnings = []
        errors = []
        
        try:
            # Get block devices
            proc = await asyncio.create_subprocess_exec(
                "lsblk", "-d", "-n", "-o", "NAME,TYPE",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await proc.communicate()
            
            devices = []
            for line in stdout.decode().strip().split("\n"):
                if line:
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] == "disk":
                        devices.append(f"/dev/{parts[0]}")
            
            if not devices:
                return TestResult(
                    test_id=self.TEST_ID,
                    test_name=self.TEST_NAME,
                    status=TestStatus.WARN,
                    duration_seconds=time.time() - start,
                    metrics={"devices": []},
                    evidence=evidence,
                    warnings=["No block devices found"],
                )
            
            overall_pass = True
            
            for device in devices:
                # Get SMART info
                cmd = ["smartctl", "-j", "-a", device]
                evidence["commands_run"].append(" ".join(cmd))
                
                proc = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await proc.communicate()
                
                device_result = {
                    "device": device,
                    "smart_available": False,
                    "health_passed": None,
                }
                
                try:
                    data = json.loads(stdout.decode())
                    smart_status = data.get("smart_support", {})
                    device_result["smart_available"] = smart_status.get("available", False)
                    
                    smart_health = data.get("smart_status", {})
                    device_result["health_passed"] = smart_health.get("passed")
                    
                    device_result["model"] = data.get("model_name", "Unknown")
                    device_result["serial"] = data.get("serial_number", "Unknown")
                    
                    if device_result["health_passed"] is False:
                        overall_pass = False
                        errors.append(f"{device}: SMART health check FAILED")
                        
                except json.JSONDecodeError:
                    device_result["errors"] = ["Failed to parse smartctl output"]
                
                metrics["devices"].append(device_result)
            
            metrics["total_devices"] = len(devices)
            metrics["smart_available_count"] = sum(
                1 for d in metrics["devices"] if d.get("smart_available")
            )
            
            status = TestStatus.PASS if overall_pass else TestStatus.FAIL
            if warnings:
                status = TestStatus.WARN
            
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
                details=f"Checked {len(devices)} device(s)"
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

