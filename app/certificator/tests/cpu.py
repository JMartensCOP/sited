"""CPU test modules."""

import asyncio
import json
from pathlib import Path

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class CPUInfoTest(BaseTest):
    """CPU Information test."""
    
    TEST_ID = "cpu_info"
    TEST_NAME = "CPU Information"
    TEST_DESCRIPTION = "Collect CPU identification and specifications"
    TEST_CATEGORY = "cpu"
    TIMEOUT_SECONDS = 30
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """lscpu is always available on Linux."""
        return True, "OK"

    async def run(self) -> TestResult:
        """Run CPU info test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["lscpu", "/proc/cpuinfo"]}
        metrics = {}
        warnings = []
        errors = []
        
        try:
            # Get CPU info via lscpu
            cmd = ["lscpu", "-J"]
            evidence["commands_run"].append(" ".join(cmd))
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                lscpu_data = json.loads(stdout.decode())
                for item in lscpu_data.get("lscpu", []):
                    field = item.get("field", "").rstrip(":")
                    data = item.get("data", "")
                    if field == "Model name":
                        metrics["model_name"] = data
                    elif field == "CPU(s)":
                        metrics["cpu_count"] = int(data)
                    elif field == "Core(s) per socket":
                        metrics["cores_per_socket"] = int(data)
                    elif field == "Socket(s)":
                        metrics["socket_count"] = int(data)
                    elif field == "CPU max MHz":
                        metrics["max_mhz"] = float(data)
                    elif field == "Architecture":
                        metrics["architecture"] = data
                    elif field == "Vendor ID":
                        metrics["vendor"] = data
            else:
                errors.append(f"lscpu failed: {stderr.decode()}")
            
            # Read /proc/cpuinfo for additional details
            cpuinfo_path = Path("/proc/cpuinfo")
            if cpuinfo_path.exists():
                cpuinfo = cpuinfo_path.read_text()
                evidence["commands_run"].append("cat /proc/cpuinfo")
                
                # Extract flags (first CPU only)
                for line in cpuinfo.split("\n"):
                    if line.startswith("flags"):
                        flags = line.split(":")[1].strip().split()
                        metrics["flags_count"] = len(flags)
                        # Check for important features
                        important_flags = ["aes", "avx", "avx2", "sse4_1", "sse4_2"]
                        metrics["features"] = {f: f in flags for f in important_flags}
                        break
            
            # Determine status
            status = TestStatus.PASS
            if metrics.get("cpu_count", 0) == 0:
                status = TestStatus.FAIL
                errors.append("No CPUs detected")
            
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
                details=f"Detected {metrics.get('model_name', 'Unknown')} with {metrics.get('cpu_count', 0)} logical CPUs"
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
class CPUStressQuickTest(BaseTest):
    """CPU Quick Stress Test."""
    
    TEST_ID = "cpu_stress_quick"
    TEST_NAME = "CPU Quick Stress Test"
    TEST_DESCRIPTION = "Short CPU stress test to verify stability"
    TEST_CATEGORY = "cpu"
    TIMEOUT_SECONDS = 120
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if stress-ng is available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "stress-ng",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "stress-ng not found"
            return True, "OK"
        except Exception as e:
            return False, str(e)

    async def run(self) -> TestResult:
        """Run CPU stress test."""
        import time
        start = time.time()
        duration_param = self.config.get("duration", 60)
        evidence = {"commands_run": [], "tools_used": ["stress-ng"]}
        metrics = {}
        warnings = []
        errors = []
        
        try:
            # Run stress-ng CPU test
            cmd = [
                "stress-ng",
                "--cpu", "0",  # Use all CPUs
                "--cpu-method", "all",
                "--timeout", f"{duration_param}s",
                "--metrics-brief",
            ]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            metrics["stress_duration_seconds"] = duration_param
            metrics["exit_code"] = proc.returncode
            
            if proc.returncode == 0:
                status = TestStatus.PASS
                metrics["completed"] = True
            else:
                status = TestStatus.FAIL
                metrics["completed"] = False
                errors.append(f"stress-ng exited with code {proc.returncode}")
                if stderr:
                    errors.append(stderr.decode()[:500])
            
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
                details=f"Stress test ran for {duration_param}s"
            )
            
        except asyncio.TimeoutError:
            duration = time.time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=["Test timed out"],
                evidence=evidence,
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

