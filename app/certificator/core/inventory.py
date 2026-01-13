"""Hardware inventory collection for Certificator."""

import asyncio
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import structlog

log = structlog.get_logger()


async def collect_inventory() -> dict[str, Any]:
    """Collect complete hardware inventory.
    
    Returns:
        Dictionary containing hardware inventory data.
    """
    inventory = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "system": await _collect_system_info(),
        "cpu": await _collect_cpu_info(),
        "memory": await _collect_memory_info(),
        "storage": await _collect_storage_info(),
        "network": await _collect_network_info(),
        "gpu": await _collect_gpu_info(),
        "usb": await _collect_usb_info(),
        "battery": await _collect_battery_info(),
        "sensors": await _collect_sensor_info(),
    }
    
    return inventory


async def _run_command(cmd: list[str], timeout: int = 30) -> tuple[int, str, str]:
    """Run a command and return (returncode, stdout, stderr)."""
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(),
            timeout=timeout,
        )
        return proc.returncode or 0, stdout.decode(), stderr.decode()
    except asyncio.TimeoutError:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)


async def _collect_system_info() -> dict[str, Any]:
    """Collect system information using dmidecode."""
    info: dict[str, Any] = {}
    
    # Try dmidecode for detailed info
    rc, stdout, _ = await _run_command(["dmidecode", "-t", "system"])
    if rc == 0:
        for line in stdout.split("\n"):
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()
                if key == "manufacturer":
                    info["manufacturer"] = value
                elif key == "product_name":
                    info["product_name"] = value
                elif key == "version":
                    info["version"] = value
                elif key == "serial_number":
                    info["serial_number"] = value
                elif key == "uuid":
                    info["uuid"] = value
                elif key == "sku_number":
                    info["sku_number"] = value
                elif key == "family":
                    info["family"] = value
    
    # Get BIOS info
    rc, stdout, _ = await _run_command(["dmidecode", "-t", "bios"])
    if rc == 0:
        for line in stdout.split("\n"):
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()
                if key == "vendor":
                    info["bios_vendor"] = value
                elif key == "version":
                    info["bios_version"] = value
                elif key == "release_date":
                    info["bios_date"] = value
    
    # Get baseboard info
    rc, stdout, _ = await _run_command(["dmidecode", "-t", "baseboard"])
    if rc == 0:
        for line in stdout.split("\n"):
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()
                if key == "manufacturer":
                    info["baseboard_manufacturer"] = value
                elif key == "product_name":
                    info["baseboard_product"] = value
                elif key == "serial_number":
                    info["baseboard_serial"] = value
    
    # Fallback to /sys/class/dmi/id if dmidecode unavailable
    dmi_path = Path("/sys/class/dmi/id")
    if dmi_path.exists():
        dmi_files = {
            "sys_vendor": "manufacturer",
            "product_name": "product_name",
            "product_version": "version",
            "product_serial": "serial_number",
            "product_uuid": "uuid",
            "bios_vendor": "bios_vendor",
            "bios_version": "bios_version",
            "bios_date": "bios_date",
        }
        for filename, key in dmi_files.items():
            file_path = dmi_path / filename
            if file_path.exists() and key not in info:
                try:
                    info[key] = file_path.read_text().strip()
                except Exception:
                    pass
    
    return info


async def _collect_cpu_info() -> dict[str, Any]:
    """Collect CPU information."""
    info: dict[str, Any] = {}
    
    # Try lscpu JSON output
    rc, stdout, _ = await _run_command(["lscpu", "-J"])
    if rc == 0:
        try:
            data = json.loads(stdout)
            for item in data.get("lscpu", []):
                field = item.get("field", "").rstrip(":")
                value = item.get("data", "")
                
                if field == "Model name":
                    info["model_name"] = value
                elif field == "Vendor ID":
                    info["vendor"] = value
                elif field == "Architecture":
                    info["architecture"] = value
                elif field == "Socket(s)":
                    info["socket_count"] = int(value)
                elif field == "Core(s) per socket":
                    info["cores_per_socket"] = int(value)
                elif field == "Thread(s) per core":
                    info["threads_per_core"] = int(value)
                elif field == "CPU(s)":
                    info["total_threads"] = int(value)
                elif field == "CPU MHz":
                    info["current_frequency_mhz"] = float(value)
                elif field == "CPU max MHz":
                    info["max_frequency_mhz"] = float(value)
                elif field == "CPU min MHz":
                    info["min_frequency_mhz"] = float(value)
                elif field == "L1d cache":
                    info.setdefault("cache", {})["l1d"] = value
                elif field == "L1i cache":
                    info.setdefault("cache", {})["l1i"] = value
                elif field == "L2 cache":
                    info.setdefault("cache", {})["l2"] = value
                elif field == "L3 cache":
                    info.setdefault("cache", {})["l3"] = value
        except json.JSONDecodeError:
            pass
    
    # Calculate total cores
    if "socket_count" in info and "cores_per_socket" in info:
        info["total_cores"] = info["socket_count"] * info["cores_per_socket"]
    
    # Get CPU flags from /proc/cpuinfo
    try:
        cpuinfo = Path("/proc/cpuinfo").read_text()
        for line in cpuinfo.split("\n"):
            if line.startswith("flags"):
                info["flags"] = line.split(":")[1].strip().split()
                break
    except Exception:
        pass
    
    return info


async def _collect_memory_info() -> dict[str, Any]:
    """Collect memory information."""
    info: dict[str, Any] = {"modules": []}
    
    # Get total memory from /proc/meminfo
    try:
        meminfo = Path("/proc/meminfo").read_text()
        for line in meminfo.split("\n"):
            if line.startswith("MemTotal:"):
                # Value is in kB
                kb = int(line.split()[1])
                info["total_bytes"] = kb * 1024
                info["total_human"] = _human_size(kb * 1024)
                break
    except Exception:
        pass
    
    # Get module details from dmidecode
    rc, stdout, _ = await _run_command(["dmidecode", "-t", "memory"])
    if rc == 0:
        current_module: dict[str, Any] = {}
        in_device = False
        slots_total = 0
        slots_populated = 0
        
        for line in stdout.split("\n"):
            line = line.strip()
            
            if line.startswith("Memory Device"):
                if current_module and current_module.get("size_bytes"):
                    info["modules"].append(current_module)
                current_module = {}
                in_device = True
                slots_total += 1
            elif in_device and ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()
                
                if key == "size":
                    if value and value != "No Module Installed":
                        slots_populated += 1
                        # Parse size (e.g., "16 GB", "8192 MB")
                        match = re.match(r"(\d+)\s*(GB|MB|KB)", value, re.I)
                        if match:
                            size = int(match.group(1))
                            unit = match.group(2).upper()
                            multiplier = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}
                            current_module["size_bytes"] = size * multiplier[unit]
                            current_module["size_human"] = value
                elif key == "locator":
                    current_module["slot"] = value
                elif key == "type":
                    current_module["type"] = value
                elif key == "speed":
                    if value and "MT/s" in value:
                        current_module["speed_mhz"] = int(value.split()[0])
                elif key == "manufacturer":
                    current_module["manufacturer"] = value
                elif key == "part_number":
                    current_module["part_number"] = value
                elif key == "serial_number":
                    current_module["serial_number"] = value
        
        # Don't forget the last module
        if current_module and current_module.get("size_bytes"):
            info["modules"].append(current_module)
        
        info["slots_total"] = slots_total
        info["slots_populated"] = slots_populated
    
    return info


async def _collect_storage_info() -> dict[str, Any]:
    """Collect storage device information."""
    info: dict[str, Any] = {"devices": []}
    
    # Use lsblk for basic info
    rc, stdout, _ = await _run_command([
        "lsblk", "-J", "-o",
        "NAME,TYPE,SIZE,MODEL,SERIAL,TRAN,ROTA,HOTPLUG,PATH"
    ])
    
    if rc == 0:
        try:
            data = json.loads(stdout)
            for device in data.get("blockdevices", []):
                if device.get("type") != "disk":
                    continue
                
                dev_info: dict[str, Any] = {
                    "name": device.get("name", ""),
                    "path": device.get("path", f"/dev/{device.get('name', '')}"),
                    "model": device.get("model", "Unknown"),
                    "serial": device.get("serial"),
                    "size_human": device.get("size", ""),
                    "bus": device.get("tran", "unknown"),
                    "rotational": device.get("rota", False),
                }
                
                # Determine type
                name = device.get("name", "")
                if name.startswith("nvme"):
                    dev_info["type"] = "nvme"
                elif device.get("rota"):
                    dev_info["type"] = "hdd"
                elif device.get("hotplug"):
                    dev_info["type"] = "usb"
                else:
                    dev_info["type"] = "ssd"
                
                # Get size in bytes
                size_str = device.get("size", "")
                dev_info["size_bytes"] = _parse_size(size_str)
                
                # Collect partition info
                partitions = []
                for child in device.get("children", []):
                    if child.get("type") == "part":
                        partitions.append({
                            "name": child.get("name", ""),
                            "size_human": child.get("size", ""),
                            "size_bytes": _parse_size(child.get("size", "")),
                        })
                dev_info["partitions"] = partitions
                
                info["devices"].append(dev_info)
                
        except json.JSONDecodeError:
            pass
    
    # Add SMART availability check
    for device in info["devices"]:
        path = device.get("path", "")
        if path:
            rc, stdout, _ = await _run_command(["smartctl", "-i", path])
            device["smart_available"] = "SMART support is: Available" in stdout
            
            if device["smart_available"]:
                rc, stdout, _ = await _run_command(["smartctl", "-H", path])
                if "PASSED" in stdout:
                    device["smart_health"] = "PASSED"
                elif "FAILED" in stdout:
                    device["smart_health"] = "FAILED"
                else:
                    device["smart_health"] = "UNKNOWN"
    
    return info


async def _collect_network_info() -> dict[str, Any]:
    """Collect network interface information."""
    info: dict[str, Any] = {"interfaces": []}
    
    # Use ip command
    rc, stdout, _ = await _run_command(["ip", "-j", "link", "show"])
    
    if rc == 0:
        try:
            interfaces = json.loads(stdout)
            for iface in interfaces:
                name = iface.get("ifname", "")
                
                # Skip loopback and virtual interfaces
                if name == "lo":
                    continue
                
                iface_info: dict[str, Any] = {
                    "name": name,
                    "mac_address": iface.get("address", ""),
                    "link_detected": iface.get("operstate", "") == "UP",
                    "is_virtual": "vir" in name.lower() or "docker" in name.lower() or "br-" in name,
                }
                
                # Get IP addresses
                rc2, stdout2, _ = await _run_command(["ip", "-j", "addr", "show", name])
                if rc2 == 0:
                    try:
                        addr_data = json.loads(stdout2)
                        ipv4 = []
                        ipv6 = []
                        for addr_iface in addr_data:
                            for addr in addr_iface.get("addr_info", []):
                                if addr.get("family") == "inet":
                                    ipv4.append(f"{addr['local']}/{addr['prefixlen']}")
                                elif addr.get("family") == "inet6":
                                    ipv6.append(f"{addr['local']}/{addr['prefixlen']}")
                        iface_info["ipv4_addresses"] = ipv4
                        iface_info["ipv6_addresses"] = ipv6
                    except json.JSONDecodeError:
                        pass
                
                # Get speed using ethtool
                rc2, stdout2, _ = await _run_command(["ethtool", name])
                if rc2 == 0:
                    for line in stdout2.split("\n"):
                        if "Speed:" in line:
                            match = re.search(r"(\d+)Mb/s", line)
                            if match:
                                iface_info["speed_mbps"] = int(match.group(1))
                        elif "Link detected:" in line:
                            iface_info["link_detected"] = "yes" in line.lower()
                
                info["interfaces"].append(iface_info)
                
        except json.JSONDecodeError:
            pass
    
    return info


async def _collect_gpu_info() -> dict[str, Any]:
    """Collect GPU information."""
    info: dict[str, Any] = {"devices": []}
    
    # Use lspci to find VGA/3D controllers
    rc, stdout, _ = await _run_command(["lspci", "-mm", "-nn"])
    if rc == 0:
        for line in stdout.split("\n"):
            if "VGA" in line or "3D" in line or "Display" in line:
                parts = line.split('"')
                if len(parts) >= 6:
                    gpu_info: dict[str, Any] = {
                        "pci_slot": parts[0].strip(),
                        "type": parts[1] if len(parts) > 1 else "",
                        "vendor": parts[3] if len(parts) > 3 else "",
                        "name": parts[5] if len(parts) > 5 else "",
                    }
                    info["devices"].append(gpu_info)
    
    # Try to get OpenGL info
    rc, stdout, _ = await _run_command(["glxinfo"])
    if rc == 0:
        for line in stdout.split("\n"):
            if "OpenGL renderer string:" in line:
                renderer = line.split(":", 1)[1].strip()
                if info["devices"]:
                    info["devices"][0]["opengl_renderer"] = renderer
            elif "OpenGL version string:" in line:
                version = line.split(":", 1)[1].strip()
                if info["devices"]:
                    info["devices"][0]["opengl_version"] = version
    
    # Check Vulkan
    rc, stdout, _ = await _run_command(["vulkaninfo", "--summary"])
    if rc == 0:
        for device in info["devices"]:
            device["vulkan_supported"] = True
    
    return info


async def _collect_usb_info() -> dict[str, Any]:
    """Collect USB device information."""
    info: dict[str, Any] = {"controllers": [], "devices": []}
    
    # Get USB devices using lsusb
    rc, stdout, _ = await _run_command(["lsusb"])
    if rc == 0:
        for line in stdout.split("\n"):
            if not line:
                continue
            # Parse: Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
            match = re.match(
                r"Bus\s+(\d+)\s+Device\s+(\d+):\s+ID\s+([0-9a-f]+):([0-9a-f]+)\s*(.*)",
                line,
                re.I
            )
            if match:
                info["devices"].append({
                    "bus": match.group(1),
                    "device": match.group(2),
                    "vendor_id": match.group(3),
                    "product_id": match.group(4),
                    "description": match.group(5).strip(),
                })
    
    return info


async def _collect_battery_info() -> dict[str, Any] | None:
    """Collect battery information if present."""
    # Check if battery exists
    battery_path = Path("/sys/class/power_supply/BAT0")
    if not battery_path.exists():
        battery_path = Path("/sys/class/power_supply/BAT1")
    
    if not battery_path.exists():
        return None
    
    info: dict[str, Any] = {"present": True}
    
    # Read sysfs values
    sysfs_map = {
        "technology": "technology",
        "model_name": "model",
        "serial_number": "serial_number",
        "cycle_count": "cycle_count",
        "status": "state",
    }
    
    for sysfs_name, info_key in sysfs_map.items():
        file_path = battery_path / sysfs_name
        if file_path.exists():
            try:
                info[info_key] = file_path.read_text().strip()
            except Exception:
                pass
    
    # Calculate health
    design_path = battery_path / "energy_full_design"
    full_path = battery_path / "energy_full"
    
    if design_path.exists() and full_path.exists():
        try:
            design = int(design_path.read_text().strip())
            full = int(full_path.read_text().strip())
            info["design_capacity_wh"] = design / 1_000_000
            info["full_charge_capacity_wh"] = full / 1_000_000
            if design > 0:
                info["health_percent"] = round((full / design) * 100, 1)
        except Exception:
            pass
    
    # Get current charge
    now_path = battery_path / "energy_now"
    if now_path.exists() and full_path.exists():
        try:
            now = int(now_path.read_text().strip())
            full = int(full_path.read_text().strip())
            if full > 0:
                info["charge_percent"] = round((now / full) * 100, 1)
        except Exception:
            pass
    
    return info


async def _collect_sensor_info() -> dict[str, Any] | None:
    """Collect temperature and fan sensor information."""
    info: dict[str, Any] = {"temperatures": [], "fans": []}
    
    # Use sensors command
    rc, stdout, _ = await _run_command(["sensors", "-j"])
    if rc == 0:
        try:
            data = json.loads(stdout)
            for chip_name, chip_data in data.items():
                for sensor_name, sensor_data in chip_data.items():
                    if isinstance(sensor_data, dict):
                        # Temperature sensor
                        for key, value in sensor_data.items():
                            if key.endswith("_input") and "temp" in sensor_name.lower():
                                info["temperatures"].append({
                                    "label": f"{chip_name}/{sensor_name}",
                                    "current_celsius": value,
                                })
                            # Fan sensor
                            elif key.endswith("_input") and "fan" in sensor_name.lower():
                                info["fans"].append({
                                    "label": f"{chip_name}/{sensor_name}",
                                    "current_rpm": int(value),
                                })
        except json.JSONDecodeError:
            pass
    
    if not info["temperatures"] and not info["fans"]:
        return None
    
    return info


def _human_size(size_bytes: int) -> str:
    """Convert bytes to human readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def _parse_size(size_str: str) -> int:
    """Parse size string like '500G' to bytes."""
    if not size_str:
        return 0
    
    match = re.match(r"([\d.]+)\s*([KMGTP]?)B?", size_str, re.I)
    if not match:
        return 0
    
    value = float(match.group(1))
    unit = match.group(2).upper()
    
    multiplier = {
        "": 1,
        "K": 1024,
        "M": 1024**2,
        "G": 1024**3,
        "T": 1024**4,
        "P": 1024**5,
    }
    
    return int(value * multiplier.get(unit, 1))

