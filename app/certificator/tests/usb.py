"""USB test modules."""

import asyncio
import re

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class USBEnumerateTest(BaseTest):
    """USB Enumeration test."""
    
    TEST_ID = "usb_enumerate"
    TEST_NAME = "USB Enumeration"
    TEST_DESCRIPTION = "Enumerate USB devices"
    TEST_CATEGORY = "usb"
    TIMEOUT_SECONDS = 10
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """lsusb is usually available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "lsusb",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "lsusb not found"
            return True, "OK"
        except Exception:
            return False, "lsusb not found"

    async def run(self) -> TestResult:
        """Run USB enumeration test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["lsusb"]}
        metrics = {"devices": []}
        warnings = []
        errors = []
        
        try:
            cmd = ["lsusb"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                for line in stdout.decode().split("\n"):
                    if not line:
                        continue
                    # Parse: Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
                    match = re.match(
                        r"Bus\s+(\d+)\s+Device\s+(\d+):\s+ID\s+([0-9a-f]+):([0-9a-f]+)\s*(.*)",
                        line,
                        re.I
                    )
                    if match:
                        metrics["devices"].append({
                            "bus": match.group(1),
                            "device": match.group(2),
                            "vendor_id": match.group(3),
                            "product_id": match.group(4),
                            "description": match.group(5).strip(),
                        })
            else:
                errors.append(f"lsusb failed: {stderr.decode()}")
            
            status = TestStatus.PASS
            metrics["total_devices"] = len(metrics["devices"])
            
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
                details=f"Found {len(metrics['devices'])} USB device(s)"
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

