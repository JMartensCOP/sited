# Test Module Specifications

## Test Plugin Architecture

### Base Test Class

```python
# app/certificator/tests/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
import time

class TestStatus(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARN = "WARN"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"

@dataclass
class TestResult:
    test_id: str
    test_name: str
    status: TestStatus
    duration_seconds: float
    metrics: dict[str, Any] = field(default_factory=dict)
    evidence: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    details: str = ""

class BaseTest(ABC):
    """Base class for all test plugins."""
    
    # Test metadata (override in subclass)
    TEST_ID: str = "base"
    TEST_NAME: str = "Base Test"
    TEST_DESCRIPTION: str = "Base test class"
    TEST_CATEGORY: str = "general"
    TEST_VERSION: str = "1.0.0"
    
    # Test configuration
    TIMEOUT_SECONDS: int = 300  # 5 minutes default
    REQUIRES_ROOT: bool = True
    DESTRUCTIVE: bool = False  # True = modifies hardware state
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.start_time: float = 0
        self.end_time: float = 0
    
    @abstractmethod
    async def run(self) -> TestResult:
        """Execute the test and return results."""
        pass
    
    @abstractmethod
    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if test can run. Returns (can_run, reason)."""
        pass
    
    def get_evidence(self) -> dict:
        """Return evidence of commands/tools used."""
        return {
            "test_version": self.TEST_VERSION,
            "tools_used": [],
            "commands_run": [],
        }
```

## Test Catalog

### MVP Tests (v0.1)

| Test ID | Name | Category | Duration | Tools | Destructive |
|---------|------|----------|----------|-------|-------------|
| `cpu_info` | CPU Information | CPU | 5s | lscpu, /proc/cpuinfo | No |
| `cpu_stress_quick` | CPU Quick Stress | CPU | 60s | stress-ng | No |
| `ram_info` | Memory Information | RAM | 5s | dmidecode, /proc/meminfo | No |
| `ram_quick` | Memory Quick Test | RAM | 60s | memtester (128MB) | No |
| `storage_smart` | Storage SMART | Storage | 30s | smartctl | No |
| `storage_info` | Storage Information | Storage | 10s | lsblk, hdparm | No |
| `network_info` | Network Information | Network | 10s | ip, ethtool | No |
| `network_link` | Network Link Status | Network | 5s | ethtool | No |
| `usb_enumerate` | USB Enumeration | USB | 5s | lsusb | No |

### v1.0 Tests (Full Suite)

| Test ID | Name | Category | Duration | Tools | Destructive |
|---------|------|----------|----------|-------|-------------|
| `cpu_stress_full` | CPU Full Stress | CPU | 300s | stress-ng | No |
| `cpu_features` | CPU Feature Check | CPU | 10s | cpuid | No |
| `ram_full` | Memory Full Test | RAM | 600s | memtester (all) | No |
| `ram_spd` | Memory SPD Info | RAM | 10s | decode-dimms | No |
| `storage_nvme` | NVMe Health | Storage | 30s | nvme-cli | No |
| `storage_surface` | Surface Scan | Storage | 600s | badblocks -n | No |
| `storage_perf` | Storage Performance | Storage | 120s | fio (read-only) | No |
| `gpu_detect` | GPU Detection | GPU | 10s | lspci, glxinfo | No |
| `gpu_vulkan` | Vulkan Smoke Test | GPU | 30s | vulkaninfo | No |
| `network_iperf` | Network Throughput | Network | 60s | iperf3 | No |
| `battery_info` | Battery Status | Battery | 10s | upower | No |
| `battery_health` | Battery Health | Battery | 10s | acpi | No |
| `sensors_temp` | Temperature Sensors | Sensors | 10s | sensors | No |
| `sensors_fan` | Fan Status | Sensors | 10s | sensors | No |

### v2.0 Tests (Extended)

| Test ID | Name | Category | Duration | Tools | Destructive |
|---------|------|----------|----------|-------|-------------|
| `cpu_benchmark` | CPU Benchmark | CPU | 300s | sysbench | No |
| `ram_memtest` | RAM Comprehensive | RAM | 3600s | memtest86+ | No |
| `storage_trim` | TRIM Support Check | Storage | 10s | hdparm | No |
| `gpu_opengl` | OpenGL Test | GPU | 60s | glmark2 | No |
| `audio_detect` | Audio Detection | Audio | 10s | aplay | No |
| `display_detect` | Display Detection | Display | 10s | xrandr | No |
| `bluetooth_scan` | Bluetooth Scan | Wireless | 30s | bluetoothctl | No |
| `wifi_scan` | WiFi Scan | Wireless | 30s | iw | No |
| `tpm_detect` | TPM Detection | Security | 10s | tpm2_getcap | No |
| `bios_info` | BIOS/UEFI Info | System | 10s | dmidecode | No |

## Test Profiles

### Quick Profile (~5 minutes)
```json
{
  "profile_id": "quick",
  "profile_name": "Quick Test",
  "description": "Fast hardware verification",
  "estimated_duration_minutes": 5,
  "tests": [
    {"test_id": "cpu_info", "enabled": true},
    {"test_id": "cpu_stress_quick", "enabled": true, "params": {"duration": 30}},
    {"test_id": "ram_info", "enabled": true},
    {"test_id": "ram_quick", "enabled": true, "params": {"size_mb": 128}},
    {"test_id": "storage_smart", "enabled": true},
    {"test_id": "storage_info", "enabled": true},
    {"test_id": "network_info", "enabled": true},
    {"test_id": "network_link", "enabled": true},
    {"test_id": "usb_enumerate", "enabled": true}
  ]
}
```

### Full Profile (~30 minutes)
```json
{
  "profile_id": "full",
  "profile_name": "Full Test",
  "description": "Comprehensive hardware testing",
  "estimated_duration_minutes": 30,
  "tests": [
    {"test_id": "cpu_info", "enabled": true},
    {"test_id": "cpu_stress_full", "enabled": true, "params": {"duration": 300}},
    {"test_id": "cpu_features", "enabled": true},
    {"test_id": "ram_info", "enabled": true},
    {"test_id": "ram_full", "enabled": true, "params": {"passes": 1}},
    {"test_id": "ram_spd", "enabled": true},
    {"test_id": "storage_smart", "enabled": true},
    {"test_id": "storage_info", "enabled": true},
    {"test_id": "storage_nvme", "enabled": true},
    {"test_id": "storage_surface", "enabled": true},
    {"test_id": "storage_perf", "enabled": true},
    {"test_id": "gpu_detect", "enabled": true},
    {"test_id": "gpu_vulkan", "enabled": true},
    {"test_id": "network_info", "enabled": true},
    {"test_id": "network_link", "enabled": true},
    {"test_id": "network_iperf", "enabled": true, "params": {"server": "auto"}},
    {"test_id": "usb_enumerate", "enabled": true},
    {"test_id": "battery_info", "enabled": true},
    {"test_id": "battery_health", "enabled": true},
    {"test_id": "sensors_temp", "enabled": true},
    {"test_id": "sensors_fan", "enabled": true}
  ]
}
```

### Diagnostics Profile (inventory only)
```json
{
  "profile_id": "diag",
  "profile_name": "Diagnostics Only",
  "description": "Inventory collection, no stress tests",
  "estimated_duration_minutes": 2,
  "tests": [
    {"test_id": "cpu_info", "enabled": true},
    {"test_id": "ram_info", "enabled": true},
    {"test_id": "storage_info", "enabled": true},
    {"test_id": "storage_smart", "enabled": true},
    {"test_id": "network_info", "enabled": true},
    {"test_id": "usb_enumerate", "enabled": true},
    {"test_id": "gpu_detect", "enabled": true},
    {"test_id": "battery_info", "enabled": true},
    {"test_id": "sensors_temp", "enabled": true}
  ]
}
```

## Test Implementation Examples

### CPU Information Test

```python
# app/certificator/tests/cpu.py
import asyncio
import json
import subprocess
from .base import BaseTest, TestResult, TestStatus

class CPUInfoTest(BaseTest):
    TEST_ID = "cpu_info"
    TEST_NAME = "CPU Information"
    TEST_DESCRIPTION = "Collect CPU identification and specifications"
    TEST_CATEGORY = "cpu"
    TIMEOUT_SECONDS = 30
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        # lscpu is always available on Linux
        return True, "OK"

    async def run(self) -> TestResult:
        start = asyncio.get_event_loop().time()
        evidence = {"commands_run": [], "tools_used": ["lscpu", "/proc/cpuinfo"]}
        metrics = {}
        warnings = []
        errors = []
        
        try:
            # Get CPU info via lscpu
            cmd = ["lscpu", "-J"]
            evidence["commands_run"].append(" ".join(cmd))
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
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
                    elif field == "Virtualization":
                        metrics["virtualization"] = data
            else:
                errors.append(f"lscpu failed: {stderr.decode()}")
            
            # Read /proc/cpuinfo for additional details
            with open("/proc/cpuinfo", "r") as f:
                cpuinfo = f.read()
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
            
            duration = asyncio.get_event_loop().time() - start
            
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
            duration = asyncio.get_event_loop().time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=[str(e)],
                evidence=evidence,
            )


class CPUStressQuickTest(BaseTest):
    TEST_ID = "cpu_stress_quick"
    TEST_NAME = "CPU Quick Stress Test"
    TEST_DESCRIPTION = "Short CPU stress test to verify stability"
    TEST_CATEGORY = "cpu"
    TIMEOUT_SECONDS = 120
    REQUIRES_ROOT = False
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        # Check if stress-ng is available
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "stress-ng",
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "stress-ng not found"
            return True, "OK"
        except Exception as e:
            return False, str(e)

    async def run(self) -> TestResult:
        start = asyncio.get_event_loop().time()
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
                "--yaml", "/dev/stdout"
            ]
            evidence["commands_run"].append(" ".join(cmd))
            
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            
            metrics["stress_duration_seconds"] = duration_param
            metrics["exit_code"] = proc.returncode
            
            if proc.returncode == 0:
                status = TestStatus.PASS
                metrics["completed"] = True
                # Parse metrics from stderr (stress-ng outputs there)
                output = stderr.decode()
                for line in output.split("\n"):
                    if "bogo-ops" in line.lower():
                        metrics["raw_output_sample"] = line.strip()
            else:
                status = TestStatus.FAIL
                metrics["completed"] = False
                errors.append(f"stress-ng exited with code {proc.returncode}")
                errors.append(stderr.decode()[:500])
            
            duration = asyncio.get_event_loop().time() - start
            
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
            duration = asyncio.get_event_loop().time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=["Test timed out"],
                evidence=evidence,
            )
        except Exception as e:
            duration = asyncio.get_event_loop().time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=[str(e)],
                evidence=evidence,
            )
```

### Storage SMART Test

```python
# app/certificator/tests/storage.py
import asyncio
import json
import subprocess
from .base import BaseTest, TestResult, TestStatus

class StorageSMARTTest(BaseTest):
    TEST_ID = "storage_smart"
    TEST_NAME = "Storage SMART Health"
    TEST_DESCRIPTION = "Check SMART health status of all storage devices"
    TEST_CATEGORY = "storage"
    TIMEOUT_SECONDS = 120
    REQUIRES_ROOT = True
    DESTRUCTIVE = False

    async def check_prerequisites(self) -> tuple[bool, str]:
        try:
            proc = await asyncio.create_subprocess_exec(
                "which", "smartctl",
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            await proc.communicate()
            if proc.returncode != 0:
                return False, "smartctl not found"
            return True, "OK"
        except Exception as e:
            return False, str(e)

    async def _get_block_devices(self) -> list[str]:
        """Get list of block devices to check."""
        cmd = ["lsblk", "-d", "-n", "-o", "NAME,TYPE"]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        
        devices = []
        for line in stdout.decode().strip().split("\n"):
            if line:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "disk":
                    devices.append(f"/dev/{parts[0]}")
        return devices

    async def _check_device_smart(self, device: str) -> dict:
        """Check SMART status for a single device."""
        result = {
            "device": device,
            "smart_available": False,
            "smart_enabled": False,
            "health_passed": None,
            "attributes": {},
            "errors": []
        }
        
        # Get SMART info in JSON format
        cmd = ["smartctl", "-j", "-a", device]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        try:
            data = json.loads(stdout.decode())
            
            # Check availability
            smart_status = data.get("smart_support", {})
            result["smart_available"] = smart_status.get("available", False)
            result["smart_enabled"] = smart_status.get("enabled", False)
            
            # Get health status
            smart_health = data.get("smart_status", {})
            result["health_passed"] = smart_health.get("passed")
            
            # Get device info
            result["model"] = data.get("model_name", "Unknown")
            result["serial"] = data.get("serial_number", "Unknown")
            result["firmware"] = data.get("firmware_version", "Unknown")
            
            # Get key SMART attributes
            ata_attrs = data.get("ata_smart_attributes", {}).get("table", [])
            nvme_attrs = data.get("nvme_smart_health_information_log", {})
            
            if ata_attrs:
                for attr in ata_attrs:
                    name = attr.get("name", "")
                    if name in ["Reallocated_Sector_Ct", "Current_Pending_Sector", 
                               "Power_On_Hours", "Temperature_Celsius"]:
                        result["attributes"][name] = {
                            "value": attr.get("value"),
                            "raw": attr.get("raw", {}).get("value"),
                            "threshold": attr.get("thresh")
                        }
            
            if nvme_attrs:
                result["attributes"]["percentage_used"] = nvme_attrs.get("percentage_used")
                result["attributes"]["power_on_hours"] = nvme_attrs.get("power_on_hours")
                result["attributes"]["temperature"] = nvme_attrs.get("temperature")
                result["attributes"]["available_spare"] = nvme_attrs.get("available_spare")
                result["attributes"]["media_errors"] = nvme_attrs.get("media_errors")
                
        except json.JSONDecodeError:
            result["errors"].append("Failed to parse smartctl JSON output")
        except Exception as e:
            result["errors"].append(str(e))
        
        return result

    async def run(self) -> TestResult:
        start = asyncio.get_event_loop().time()
        evidence = {"commands_run": [], "tools_used": ["smartctl", "lsblk"]}
        metrics = {"devices": []}
        warnings = []
        errors = []
        
        try:
            devices = await self._get_block_devices()
            evidence["commands_run"].append("lsblk -d -n -o NAME,TYPE")
            
            if not devices:
                return TestResult(
                    test_id=self.TEST_ID,
                    test_name=self.TEST_NAME,
                    status=TestStatus.WARN,
                    duration_seconds=asyncio.get_event_loop().time() - start,
                    metrics={"devices": []},
                    evidence=evidence,
                    warnings=["No block devices found"],
                )
            
            overall_pass = True
            
            for device in devices:
                evidence["commands_run"].append(f"smartctl -j -a {device}")
                device_result = await self._check_device_smart(device)
                metrics["devices"].append(device_result)
                
                if device_result.get("errors"):
                    errors.extend(device_result["errors"])
                
                if not device_result.get("smart_available"):
                    warnings.append(f"{device}: SMART not available")
                elif device_result.get("health_passed") is False:
                    overall_pass = False
                    errors.append(f"{device}: SMART health check FAILED")
            
            metrics["total_devices"] = len(devices)
            metrics["smart_available_count"] = sum(
                1 for d in metrics["devices"] if d.get("smart_available")
            )
            
            if overall_pass:
                status = TestStatus.PASS if not warnings else TestStatus.WARN
            else:
                status = TestStatus.FAIL
            
            duration = asyncio.get_event_loop().time() - start
            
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
            duration = asyncio.get_event_loop().time() - start
            return TestResult(
                test_id=self.TEST_ID,
                test_name=self.TEST_NAME,
                status=TestStatus.ERROR,
                duration_seconds=duration,
                errors=[str(e)],
                evidence=evidence,
            )
```

## Test Result JSON Examples

### CPU Info Result
```json
{
  "test_id": "cpu_info",
  "test_name": "CPU Information",
  "status": "PASS",
  "duration_seconds": 0.234,
  "metrics": {
    "model_name": "AMD Ryzen 7 5800X 8-Core Processor",
    "cpu_count": 16,
    "cores_per_socket": 8,
    "socket_count": 1,
    "max_mhz": 4850.0,
    "architecture": "x86_64",
    "virtualization": "AMD-V",
    "flags_count": 142,
    "features": {
      "aes": true,
      "avx": true,
      "avx2": true,
      "sse4_1": true,
      "sse4_2": true
    }
  },
  "evidence": {
    "commands_run": [
      "lscpu -J",
      "cat /proc/cpuinfo"
    ],
    "tools_used": ["lscpu", "/proc/cpuinfo"],
    "test_version": "1.0.0"
  },
  "warnings": [],
  "errors": [],
  "details": "Detected AMD Ryzen 7 5800X 8-Core Processor with 16 logical CPUs"
}
```

### Storage SMART Result
```json
{
  "test_id": "storage_smart",
  "test_name": "Storage SMART Health",
  "status": "PASS",
  "duration_seconds": 2.456,
  "metrics": {
    "total_devices": 2,
    "smart_available_count": 2,
    "devices": [
      {
        "device": "/dev/nvme0n1",
        "smart_available": true,
        "smart_enabled": true,
        "health_passed": true,
        "model": "Samsung SSD 980 PRO 1TB",
        "serial": "S5GXNG0N123456",
        "firmware": "5B2QGXA7",
        "attributes": {
          "percentage_used": 2,
          "power_on_hours": 1234,
          "temperature": 35,
          "available_spare": 100,
          "media_errors": 0
        },
        "errors": []
      },
      {
        "device": "/dev/sda",
        "smart_available": true,
        "smart_enabled": true,
        "health_passed": true,
        "model": "WDC WD10EZEX-00WN4A0",
        "serial": "WD-WMC3T0123456",
        "firmware": "01.01A01",
        "attributes": {
          "Reallocated_Sector_Ct": {
            "value": 100,
            "raw": 0,
            "threshold": 5
          },
          "Power_On_Hours": {
            "value": 80,
            "raw": 12345,
            "threshold": 0
          },
          "Temperature_Celsius": {
            "value": 40,
            "raw": 40,
            "threshold": 0
          }
        },
        "errors": []
      }
    ]
  },
  "evidence": {
    "commands_run": [
      "lsblk -d -n -o NAME,TYPE",
      "smartctl -j -a /dev/nvme0n1",
      "smartctl -j -a /dev/sda"
    ],
    "tools_used": ["smartctl", "lsblk"],
    "test_version": "1.0.0"
  },
  "warnings": [],
  "errors": [],
  "details": "Checked 2 device(s)"
}
```

## Required Packages (packages.x86_64)

```
# Base system
base
linux
linux-firmware
mkinitcpio
mkinitcpio-archiso
mkinitcpio-nfs-utils

# Hardware detection
dmidecode
lshw
pciutils
usbutils
hdparm
nvme-cli
smartmontools
i2c-tools
lm_sensors

# CPU testing
stress-ng
cpupower
cpuid

# Memory testing
memtester

# Storage testing
fio
badblocks
parted
gptfdisk

# Network testing
ethtool
iperf3
iproute2
iputils

# GPU (minimal)
mesa
mesa-utils
vulkan-tools
vulkan-icd-loader

# Power/Battery
acpi
upower

# Python runtime
python
python-pip

# Utilities
jq
curl
wget
openssh
rsync
unzip
zip
```

