"""GPU test modules."""

import asyncio

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class GPUDetectTest(BaseTest):
    """GPU Detection test."""
    
    TEST_ID = "gpu_detect"
    TEST_NAME = "GPU Detection"
    TEST_DESCRIPTION = "Detect graphics processing units"
    TEST_CATEGORY = "gpu"
    TIMEOUT_SECONDS = 30
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """lspci is usually available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "lspci",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "lspci not found"
            return True, "OK"
        except Exception:
            return False, "lspci not found"

    async def run(self) -> TestResult:
        """Run GPU detection test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["lspci"]}
        metrics = {"devices": []}
        warnings = []
        errors = []
        
        try:
            # Use lspci to find VGA/3D controllers
            cmd = ["lspci", "-mm", "-nn"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                for line in stdout.decode().split("\n"):
                    if "VGA" in line or "3D" in line or "Display" in line:
                        parts = line.split('"')
                        if len(parts) >= 6:
                            metrics["devices"].append({
                                "pci_slot": parts[0].strip(),
                                "type": parts[1] if len(parts) > 1 else "",
                                "vendor": parts[3] if len(parts) > 3 else "",
                                "name": parts[5] if len(parts) > 5 else "",
                            })
            else:
                errors.append(f"lspci failed: {stderr.decode()}")
            
            status = TestStatus.PASS
            if not metrics["devices"]:
                warnings.append("No GPU devices found")
            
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
                details=f"Found {len(metrics['devices'])} GPU device(s)"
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

