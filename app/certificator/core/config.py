"""Configuration management for Certificator.

Loads configuration from multiple sources in order of precedence:
1. Command-line arguments (highest)
2. Environment variables
3. Configuration file
4. Kernel command line (for PXE boot)
5. USB config key
6. Server-fetched config
7. Built-in defaults (lowest)
"""

import json
import os
from pathlib import Path
from typing import Any

import structlog

log = structlog.get_logger()

# Default configuration
DEFAULT_CONFIG = {
    "site_id": "DEFAULT",
    "site_name": "Default Site",
    "profile": "quick",
    "offline_mode": False,
    "autostart": False,
    "server": {
        "api_url": None,
        "upload_url": None,
        "config_url": None,
        "upload_token": None,
        "verify_tls": True,
    },
    "signing": {
        "key_id": None,
        "public_key": None,
        "private_key": None,
        "private_key_source": "server",  # server, cmdline, usb, embedded
    },
    "upload": {
        "enabled": True,
        "method": "https",  # https, smb, nfs, usb
        "retry_count": 3,
        "retry_delay_seconds": 30,
    },
    "output": {
        "directory": "/run/certificator",
        "bundle_format": "zip",
    },
}


def load_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load configuration from all sources.
    
    Args:
        config_path: Optional path to a JSON config file.
        
    Returns:
        Merged configuration dictionary.
    """
    config = DEFAULT_CONFIG.copy()
    
    # 1. Load from kernel command line (PXE boot parameters)
    cmdline_config = _load_kernel_cmdline()
    config = _deep_merge(config, cmdline_config)
    
    # 2. Check for USB config key
    usb_config = _load_usb_config()
    if usb_config:
        config = _deep_merge(config, usb_config)
    
    # 3. Load from config file if specified
    if config_path and config_path.exists():
        file_config = json.loads(config_path.read_text())
        config = _deep_merge(config, file_config)
    
    # 4. Load from environment variables
    env_config = _load_env_config()
    config = _deep_merge(config, env_config)
    
    # 5. Try to fetch config from server if URL is set
    if config.get("server", {}).get("config_url") and not config.get("offline_mode"):
        server_config = _fetch_server_config(config)
        if server_config:
            config = _deep_merge(config, server_config)
    
    log.info(
        "Configuration loaded",
        site_id=config.get("site_id"),
        profile=config.get("profile"),
        offline=config.get("offline_mode"),
    )
    
    return config


def _load_kernel_cmdline() -> dict[str, Any]:
    """Parse kernel command line for cert_* parameters."""
    config: dict[str, Any] = {}
    
    try:
        cmdline_path = Path("/proc/cmdline")
        if not cmdline_path.exists():
            return config
            
        cmdline = cmdline_path.read_text().strip()
        
        # Parse key=value pairs
        for param in cmdline.split():
            if "=" in param:
                key, value = param.split("=", 1)
            else:
                key, value = param, "true"
            
            # Only process cert_* parameters
            if not key.startswith("cert_"):
                continue
                
            # Map kernel parameters to config keys
            key = key[5:]  # Remove cert_ prefix
            
            # Handle boolean values
            if value.lower() in ("true", "1", "yes"):
                value = True
            elif value.lower() in ("false", "0", "no"):
                value = False
            
            # Map to config structure
            if key == "server":
                config.setdefault("server", {})["api_url"] = value
            elif key == "site":
                config["site_id"] = value
            elif key == "profile":
                config["profile"] = value
            elif key == "offline":
                config["offline_mode"] = value
            elif key == "autostart":
                config["autostart"] = value
            elif key == "upload_url":
                config.setdefault("server", {})["upload_url"] = value
            elif key == "token":
                config.setdefault("server", {})["upload_token"] = value
            elif key == "key":
                config.setdefault("signing", {})["private_key"] = value
            elif key == "key_id":
                config.setdefault("signing", {})["key_id"] = value
            elif key == "operator":
                config["operator_id"] = value
                
    except Exception as e:
        log.warning("Failed to parse kernel cmdline", error=str(e))
    
    return config


def _load_usb_config() -> dict[str, Any] | None:
    """Look for and load configuration from a USB config key."""
    # Look for USB drive with label CERT-KEY
    usb_paths = [
        Path("/run/media/root/CERT-KEY"),
        Path("/media/CERT-KEY"),
        Path("/mnt/cert-key"),
    ]
    
    # Also check /dev/disk/by-label
    label_path = Path("/dev/disk/by-label/CERT-KEY")
    if label_path.exists():
        # Would need to mount it first
        pass
    
    for usb_path in usb_paths:
        config_file = usb_path / "site.json"
        if config_file.exists():
            try:
                config = json.loads(config_file.read_text())
                
                # Also load keys if present
                private_key_file = usb_path / "private.key"
                if private_key_file.exists():
                    key_content = private_key_file.read_text().strip()
                    # Skip comment lines
                    key_lines = [l for l in key_content.split("\n") if not l.startswith("#")]
                    config.setdefault("signing", {})["private_key"] = key_lines[-1]
                    config.setdefault("signing", {})["private_key_source"] = "usb"
                
                log.info("Loaded config from USB", path=str(usb_path))
                return config
                
            except Exception as e:
                log.warning("Failed to load USB config", path=str(usb_path), error=str(e))
    
    return None


def _load_env_config() -> dict[str, Any]:
    """Load configuration from environment variables."""
    config: dict[str, Any] = {}
    
    env_map = {
        "CERT_SITE_ID": "site_id",
        "CERT_PROFILE": "profile",
        "CERT_OFFLINE": "offline_mode",
        "CERT_SERVER_URL": ("server", "api_url"),
        "CERT_UPLOAD_URL": ("server", "upload_url"),
        "CERT_UPLOAD_TOKEN": ("server", "upload_token"),
        "CERT_KEY_ID": ("signing", "key_id"),
    }
    
    for env_var, config_key in env_map.items():
        value = os.environ.get(env_var)
        if value is not None:
            if isinstance(config_key, tuple):
                # Nested key
                section, key = config_key
                config.setdefault(section, {})[key] = value
            else:
                config[config_key] = value
    
    return config


def _fetch_server_config(config: dict) -> dict[str, Any] | None:
    """Fetch configuration from the server."""
    import asyncio
    import aiohttp
    
    async def fetch():
        config_url = config.get("server", {}).get("config_url")
        if not config_url:
            api_url = config.get("server", {}).get("api_url")
            if api_url:
                site_id = config.get("site_id", "DEFAULT")
                config_url = f"{api_url}/api/v1/config/{site_id}"
        
        if not config_url:
            return None
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(config_url, timeout=10) as resp:
                    if resp.status == 200:
                        return await resp.json()
        except Exception as e:
            log.warning("Failed to fetch server config", url=config_url, error=str(e))
        
        return None
    
    try:
        return asyncio.run(fetch())
    except Exception:
        return None


def _deep_merge(base: dict, override: dict) -> dict:
    """Deep merge two dictionaries."""
    result = base.copy()
    
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    
    return result

