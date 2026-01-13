"""Network test modules."""

import asyncio
import json

from .base import BaseTest, TestResult, TestStatus
from ..core.runner import register_test


@register_test
class NetworkInfoTest(BaseTest):
    """Network Information test."""
    
    TEST_ID = "network_info"
    TEST_NAME = "Network Information"
    TEST_DESCRIPTION = "Collect network interface information"
    TEST_CATEGORY = "network"
    TIMEOUT_SECONDS = 30
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """ip command is always available."""
        return True, "OK"

    async def run(self) -> TestResult:
        """Run network info test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["ip"]}
        metrics = {"interfaces": []}
        warnings = []
        errors = []
        
        try:
            # Get network interfaces
            cmd = ["ip", "-j", "link", "show"]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            if proc.returncode == 0:
                try:
                    interfaces = json.loads(stdout.decode())
                    for iface in interfaces:
                        name = iface.get("ifname", "")
                        if name == "lo":
                            continue
                        
                        metrics["interfaces"].append({
                            "name": name,
                            "mac_address": iface.get("address", ""),
                            "link_detected": iface.get("operstate", "") == "UP",
                        })
                except json.JSONDecodeError:
                    errors.append("Failed to parse ip output")
            else:
                errors.append(f"ip command failed: {stderr.decode()}")
            
            status = TestStatus.PASS if not errors else TestStatus.FAIL
            if not metrics["interfaces"]:
                warnings.append("No network interfaces found")
            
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
                details=f"Found {len(metrics['interfaces'])} network interface(s)"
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
class NetworkLinkTest(BaseTest):
    """Network Link Status test."""
    
    TEST_ID = "network_link"
    TEST_NAME = "Network Link Status"
    TEST_DESCRIPTION = "Check network link status"
    TEST_CATEGORY = "network"
    TIMEOUT_SECONDS = 10
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        """ethtool is usually available."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "ethtool",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "ethtool not found"
            return True, "OK"
        except Exception:
            return False, "ethtool not found"

    async def run(self) -> TestResult:
        """Run network link test."""
        import time
        start = time.time()
        evidence = {"commands_run": [], "tools_used": ["ethtool", "ip"]}
        metrics = {"interfaces": []}
        warnings = []
        errors = []
        
        try:
            # Get physical interfaces
            proc = await asyncio.create_subprocess_exec(
                "ip", "-j", "link", "show",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await proc.communicate()
            
            interfaces = json.loads(stdout.decode())
            for iface in interfaces:
                name = iface.get("ifname", "")
                if name == "lo" or "vir" in name.lower():
                    continue
                
                # Check link with ethtool
                cmd = ["ethtool", name]
                evidence["commands_run"].append(" ".join(cmd))
                
                proc2 = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
                )
                stdout2, _ = await proc2.communicate()
                
                link_up = "Link detected: yes" in stdout2.decode()
                
                metrics["interfaces"].append({
                    "name": name,
                    "link_detected": link_up,
                })
            
            status = TestStatus.PASS
            if not metrics["interfaces"]:
                warnings.append("No network interfaces found")
            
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
                details=f"Checked {len(metrics['interfaces'])} interface(s)"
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

