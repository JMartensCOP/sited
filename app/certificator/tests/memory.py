"""Memory test modules."""

import asyncio
from pathlib import Path

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class RAMInfoTest(BaseTest):
    """RAM Information test."""
    
    TEST_ID = "ram_info"
    TEST_NAME = "Memory Information"
    TEST_DESCRIPTION = "Collect memory specifications"
    TEST_CATEGORY = "memory"
    TIMEOUT_SECONDS = 30
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Always available."""
        return True, "OK"

    async def run(self) -> TestResult:
        """Run RAM info test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["/proc/meminfo", "dmidecode"]}
        metrics = {}
        warnings = []
        errors = []
        
        try:
            # Get total memory from /proc/meminfo
            meminfo_path = Path("/proc/meminfo")
            if meminfo_path.exists():
                meminfo = meminfo_path.read_text()
                evidence["commands_run"].append("cat /proc/meminfo")
                for line in meminfo.split("\n"):
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        metrics["total_bytes"] = kb * 1024
                        metrics["total_human"] = self._human_size(kb * 1024)
                        break
            
            # Try dmidecode for module info
            proc = await asyncio.create_subprocess_exec(
                "dmidecode", "-t", "memory",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await proc.communicate()
            
            if proc.returncode == 0:
                evidence["commands_run"].append("dmidecode -t memory")
                # Parse output (simplified)
                output = stdout.decode()
                metrics["slots_total"] = output.count("Memory Device")
                metrics["slots_populated"] = output.count("Size:") - output.count("Size: No Module Installed")
            
            status = TestStatus.PASS
            if metrics.get("total_bytes", 0) == 0:
                status = TestStatus.FAIL
                errors.append("No memory detected")
            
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
                details=f"Total memory: {metrics.get('total_human', 'Unknown')}"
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
    
    def _human_size(self, size_bytes: int) -> str:
        """Convert bytes to human readable."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} PB"


@register_test
class RAMQuickTest(BaseTest):
    """RAM Quick Test."""
    
    TEST_ID = "ram_quick"
    TEST_NAME = "Memory Quick Test"
    TEST_DESCRIPTION = "Quick memory test using memtester"
    TEST_CATEGORY = "memory"
    TIMEOUT_SECONDS = 120
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if memtester is available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "memtester",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "memtester not found"
            return True, "OK"
        except Exception:
            return False, "memtester not found"

    async def run(self) -> TestResult:
        """Run RAM quick test."""
        import time
        start = time.time()
        size_mb = self.config.get("size_mb", 128)
        evidence = {"commands_run": [], "tools_used": ["memtester"]}
        metrics = {"size_mb": size_mb}
        warnings = []
        errors = []
        
        try:
            cmd = ["memtester", f"{size_mb}M", "1"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            metrics["exit_code"] = proc.returncode
            
            if proc.returncode == 0:
                status = TestStatus.PASS
                metrics["completed"] = True
            else:
                status = TestStatus.FAIL
                metrics["completed"] = False
                errors.append(f"memtester exited with code {proc.returncode}")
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
                details=f"Tested {size_mb}MB of memory"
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

