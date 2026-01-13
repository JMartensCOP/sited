# JSON Schemas

## Schema Overview

All JSON outputs are validated against schemas to ensure consistency and enable reliable parsing by downstream systems.

## manifest.schema.json

The top-level manifest that describes the entire certificate bundle.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://certificator.local/schemas/manifest.schema.json",
  "title": "Certificator Manifest",
  "description": "Top-level manifest for a certificate bundle",
  "type": "object",
  "required": [
    "schema_version",
    "manifest_id",
    "generated_at",
    "site_id",
    "machine_id",
    "profile_id",
    "overall_status",
    "inventory_ref",
    "tests",
    "files"
  ],
  "properties": {
    "schema_version": {
      "type": "string",
      "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$",
      "description": "Schema version (semver)",
      "examples": ["1.0.0"]
    },
    "manifest_id": {
      "type": "string",
      "format": "uuid",
      "description": "Unique identifier for this manifest"
    },
    "generated_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp when bundle was generated"
    },
    "site_id": {
      "type": "string",
      "minLength": 1,
      "maxLength": 64,
      "pattern": "^[A-Za-z0-9_-]+$",
      "description": "Site identifier"
    },
    "machine_id": {
      "type": "object",
      "required": ["serial_number", "uuid"],
      "properties": {
        "serial_number": {
          "type": "string",
          "description": "System serial number from DMI"
        },
        "uuid": {
          "type": "string",
          "description": "System UUID from DMI"
        },
        "asset_tag": {
          "type": ["string", "null"],
          "description": "Asset tag if available"
        },
        "hostname": {
          "type": "string",
          "description": "Hostname during test"
        }
      }
    },
    "operator_id": {
      "type": ["string", "null"],
      "description": "Operator identifier if provided"
    },
    "profile_id": {
      "type": "string",
      "description": "Test profile used",
      "examples": ["quick", "full", "diag"]
    },
    "profile_name": {
      "type": "string",
      "description": "Human-readable profile name"
    },
    "overall_status": {
      "type": "string",
      "enum": ["PASS", "FAIL", "WARN", "ERROR", "INCOMPLETE"],
      "description": "Aggregate status of all tests"
    },
    "test_start_time": {
      "type": "string",
      "format": "date-time"
    },
    "test_end_time": {
      "type": "string",
      "format": "date-time"
    },
    "total_duration_seconds": {
      "type": "number",
      "minimum": 0
    },
    "inventory_ref": {
      "type": "string",
      "description": "Path to inventory.json within bundle",
      "examples": ["inventory.json"]
    },
    "tests": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["test_id", "status", "result_ref"],
        "properties": {
          "test_id": {
            "type": "string"
          },
          "test_name": {
            "type": "string"
          },
          "status": {
            "type": "string",
            "enum": ["PASS", "FAIL", "WARN", "ERROR", "SKIPPED"]
          },
          "duration_seconds": {
            "type": "number"
          },
          "result_ref": {
            "type": "string",
            "description": "Path to test result JSON within bundle"
          }
        }
      }
    },
    "files": {
      "type": "object",
      "description": "Map of filename to SHA256 hash",
      "additionalProperties": {
        "type": "string",
        "pattern": "^[a-f0-9]{64}$"
      }
    },
    "certificator_version": {
      "type": "string",
      "description": "Version of Certificator that generated this"
    },
    "boot_mode": {
      "type": "string",
      "enum": ["pxe", "iso", "installed"],
      "description": "How Certificator was booted"
    },
    "network_available": {
      "type": "boolean",
      "description": "Whether network was available during test"
    },
    "upload_status": {
      "type": "string",
      "enum": ["pending", "uploaded", "failed", "offline"],
      "description": "Bundle upload status"
    }
  }
}
```

## inventory.schema.json

Hardware inventory collected from the system.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://certificator.local/schemas/inventory.schema.json",
  "title": "Hardware Inventory",
  "description": "Detailed hardware inventory of the tested system",
  "type": "object",
  "required": ["collected_at", "system", "cpu", "memory", "storage", "network"],
  "properties": {
    "collected_at": {
      "type": "string",
      "format": "date-time"
    },
    "system": {
      "type": "object",
      "properties": {
        "manufacturer": {"type": "string"},
        "product_name": {"type": "string"},
        "version": {"type": "string"},
        "serial_number": {"type": "string"},
        "uuid": {"type": "string"},
        "sku_number": {"type": ["string", "null"]},
        "family": {"type": ["string", "null"]},
        "bios_vendor": {"type": "string"},
        "bios_version": {"type": "string"},
        "bios_date": {"type": "string"},
        "baseboard_manufacturer": {"type": ["string", "null"]},
        "baseboard_product": {"type": ["string", "null"]},
        "baseboard_serial": {"type": ["string", "null"]}
      }
    },
    "cpu": {
      "type": "object",
      "properties": {
        "model_name": {"type": "string"},
        "vendor": {"type": "string"},
        "architecture": {"type": "string"},
        "socket_count": {"type": "integer", "minimum": 1},
        "cores_per_socket": {"type": "integer", "minimum": 1},
        "threads_per_core": {"type": "integer", "minimum": 1},
        "total_cores": {"type": "integer", "minimum": 1},
        "total_threads": {"type": "integer", "minimum": 1},
        "base_frequency_mhz": {"type": ["number", "null"]},
        "max_frequency_mhz": {"type": ["number", "null"]},
        "cache": {
          "type": "object",
          "properties": {
            "l1d": {"type": ["string", "null"]},
            "l1i": {"type": ["string", "null"]},
            "l2": {"type": ["string", "null"]},
            "l3": {"type": ["string", "null"]}
          }
        },
        "flags": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "memory": {
      "type": "object",
      "properties": {
        "total_bytes": {"type": "integer"},
        "total_human": {"type": "string"},
        "slots_populated": {"type": "integer"},
        "slots_total": {"type": "integer"},
        "modules": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "slot": {"type": "string"},
              "type": {"type": "string"},
              "size_bytes": {"type": "integer"},
              "size_human": {"type": "string"},
              "speed_mhz": {"type": ["integer", "null"]},
              "manufacturer": {"type": ["string", "null"]},
              "part_number": {"type": ["string", "null"]},
              "serial_number": {"type": ["string", "null"]}
            }
          }
        }
      }
    },
    "storage": {
      "type": "object",
      "properties": {
        "devices": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": {"type": "string"},
              "path": {"type": "string"},
              "type": {"type": "string", "enum": ["disk", "nvme", "ssd", "hdd", "usb", "mmc", "unknown"]},
              "model": {"type": "string"},
              "serial": {"type": ["string", "null"]},
              "firmware": {"type": ["string", "null"]},
              "size_bytes": {"type": "integer"},
              "size_human": {"type": "string"},
              "bus": {"type": "string"},
              "smart_available": {"type": "boolean"},
              "smart_health": {"type": ["string", "null"]},
              "partitions": {
                "type": "array",
                "items": {
                  "type": "object",
                  "properties": {
                    "name": {"type": "string"},
                    "size_bytes": {"type": "integer"},
                    "filesystem": {"type": ["string", "null"]},
                    "mountpoint": {"type": ["string", "null"]}
                  }
                }
              }
            }
          }
        }
      }
    },
    "network": {
      "type": "object",
      "properties": {
        "interfaces": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": {"type": "string"},
              "mac_address": {"type": "string"},
              "driver": {"type": ["string", "null"]},
              "speed_mbps": {"type": ["integer", "null"]},
              "link_detected": {"type": "boolean"},
              "ipv4_addresses": {
                "type": "array",
                "items": {"type": "string"}
              },
              "ipv6_addresses": {
                "type": "array",
                "items": {"type": "string"}
              },
              "pci_slot": {"type": ["string", "null"]},
              "is_virtual": {"type": "boolean"}
            }
          }
        }
      }
    },
    "gpu": {
      "type": "object",
      "properties": {
        "devices": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": {"type": "string"},
              "vendor": {"type": "string"},
              "driver": {"type": ["string", "null"]},
              "pci_slot": {"type": "string"},
              "memory_bytes": {"type": ["integer", "null"]},
              "opengl_renderer": {"type": ["string", "null"]},
              "opengl_version": {"type": ["string", "null"]},
              "vulkan_supported": {"type": ["boolean", "null"]}
            }
          }
        }
      }
    },
    "usb": {
      "type": "object",
      "properties": {
        "controllers": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": {"type": "string"},
              "driver": {"type": "string"},
              "pci_slot": {"type": "string"}
            }
          }
        },
        "devices": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "bus": {"type": "string"},
              "device": {"type": "string"},
              "vendor_id": {"type": "string"},
              "product_id": {"type": "string"},
              "vendor_name": {"type": ["string", "null"]},
              "product_name": {"type": ["string", "null"]},
              "usb_version": {"type": ["string", "null"]}
            }
          }
        }
      }
    },
    "battery": {
      "type": ["object", "null"],
      "properties": {
        "present": {"type": "boolean"},
        "technology": {"type": ["string", "null"]},
        "model": {"type": ["string", "null"]},
        "serial_number": {"type": ["string", "null"]},
        "design_capacity_wh": {"type": ["number", "null"]},
        "full_charge_capacity_wh": {"type": ["number", "null"]},
        "cycle_count": {"type": ["integer", "null"]},
        "health_percent": {"type": ["number", "null"]},
        "state": {"type": "string"},
        "charge_percent": {"type": ["number", "null"]}
      }
    },
    "sensors": {
      "type": ["object", "null"],
      "properties": {
        "temperatures": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "label": {"type": "string"},
              "current_celsius": {"type": "number"},
              "high_celsius": {"type": ["number", "null"]},
              "critical_celsius": {"type": ["number", "null"]}
            }
          }
        },
        "fans": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "label": {"type": "string"},
              "current_rpm": {"type": "integer"},
              "min_rpm": {"type": ["integer", "null"]},
              "max_rpm": {"type": ["integer", "null"]}
            }
          }
        }
      }
    }
  }
}
```

## test_result.schema.json

Schema for individual test result files.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://certificator.local/schemas/test_result.schema.json",
  "title": "Test Result",
  "description": "Result from an individual test module",
  "type": "object",
  "required": ["test_id", "test_name", "status", "duration_seconds"],
  "properties": {
    "test_id": {
      "type": "string",
      "minLength": 1,
      "description": "Unique test identifier"
    },
    "test_name": {
      "type": "string",
      "description": "Human-readable test name"
    },
    "test_version": {
      "type": "string",
      "description": "Version of the test module"
    },
    "status": {
      "type": "string",
      "enum": ["PASS", "FAIL", "WARN", "ERROR", "SKIPPED"],
      "description": "Test result status"
    },
    "duration_seconds": {
      "type": "number",
      "minimum": 0,
      "description": "Time taken to run the test"
    },
    "started_at": {
      "type": "string",
      "format": "date-time"
    },
    "ended_at": {
      "type": "string",
      "format": "date-time"
    },
    "metrics": {
      "type": "object",
      "description": "Key-value pairs of measured values",
      "additionalProperties": true
    },
    "evidence": {
      "type": "object",
      "description": "Commands run, tools used, versions",
      "properties": {
        "commands_run": {
          "type": "array",
          "items": {"type": "string"}
        },
        "tools_used": {
          "type": "array",
          "items": {"type": "string"}
        },
        "test_version": {
          "type": "string"
        },
        "tool_versions": {
          "type": "object",
          "additionalProperties": {"type": "string"}
        }
      }
    },
    "warnings": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Non-fatal issues encountered"
    },
    "errors": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Errors that caused failure"
    },
    "details": {
      "type": "string",
      "description": "Human-readable summary"
    },
    "raw_output": {
      "type": ["string", "null"],
      "description": "Raw command output if relevant"
    }
  }
}
```

## config.schema.json

Configuration schema for site/profile settings.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://certificator.local/schemas/config.schema.json",
  "title": "Certificator Configuration",
  "description": "Site and runtime configuration",
  "type": "object",
  "properties": {
    "site": {
      "type": "object",
      "required": ["site_id", "site_name"],
      "properties": {
        "site_id": {
          "type": "string",
          "pattern": "^[A-Za-z0-9_-]+$"
        },
        "site_name": {
          "type": "string"
        },
        "organization": {
          "type": "string"
        },
        "contact_email": {
          "type": "string",
          "format": "email"
        },
        "location": {
          "type": "string"
        }
      }
    },
    "server": {
      "type": "object",
      "properties": {
        "api_url": {
          "type": "string",
          "format": "uri"
        },
        "upload_url": {
          "type": "string",
          "format": "uri"
        },
        "config_url": {
          "type": "string",
          "format": "uri"
        },
        "upload_token": {
          "type": "string"
        },
        "verify_tls": {
          "type": "boolean",
          "default": true
        }
      }
    },
    "signing": {
      "type": "object",
      "properties": {
        "key_id": {
          "type": "string",
          "description": "Identifier for the signing key"
        },
        "public_key": {
          "type": "string",
          "description": "Base64-encoded Ed25519 public key"
        },
        "private_key_source": {
          "type": "string",
          "enum": ["cmdline", "usb", "server", "embedded"],
          "description": "Where to obtain the private key"
        }
      }
    },
    "upload": {
      "type": "object",
      "properties": {
        "enabled": {
          "type": "boolean",
          "default": true
        },
        "method": {
          "type": "string",
          "enum": ["https", "smb", "nfs", "usb"],
          "default": "https"
        },
        "smb_share": {
          "type": "string",
          "description": "SMB share path for smb method"
        },
        "nfs_export": {
          "type": "string",
          "description": "NFS export path for nfs method"
        },
        "retry_count": {
          "type": "integer",
          "minimum": 0,
          "default": 3
        },
        "retry_delay_seconds": {
          "type": "integer",
          "minimum": 1,
          "default": 30
        }
      }
    },
    "profiles": {
      "type": "object",
      "description": "Available test profiles",
      "additionalProperties": {
        "$ref": "#/$defs/test_profile"
      }
    },
    "default_profile": {
      "type": "string",
      "default": "quick"
    },
    "offline_mode": {
      "type": "boolean",
      "default": false
    },
    "autostart": {
      "type": "boolean",
      "default": false
    }
  },
  "$defs": {
    "test_profile": {
      "type": "object",
      "required": ["profile_id", "profile_name", "tests"],
      "properties": {
        "profile_id": {
          "type": "string"
        },
        "profile_name": {
          "type": "string"
        },
        "description": {
          "type": "string"
        },
        "estimated_duration_minutes": {
          "type": "integer"
        },
        "tests": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["test_id", "enabled"],
            "properties": {
              "test_id": {"type": "string"},
              "enabled": {"type": "boolean"},
              "params": {
                "type": "object",
                "additionalProperties": true
              }
            }
          }
        }
      }
    }
  }
}
```

## signature.schema.json

Schema for the signature metadata file.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://certificator.local/schemas/signature.schema.json",
  "title": "Signature Metadata",
  "description": "Signature and verification metadata",
  "type": "object",
  "required": ["version", "algorithm", "key_id", "signed_at", "manifest_hash", "signature"],
  "properties": {
    "version": {
      "type": "string",
      "const": "1.0",
      "description": "Signature format version"
    },
    "algorithm": {
      "type": "string",
      "const": "Ed25519",
      "description": "Signature algorithm"
    },
    "key_id": {
      "type": "string",
      "description": "Identifier for the signing key"
    },
    "public_key": {
      "type": "string",
      "description": "Base64-encoded Ed25519 public key"
    },
    "signed_at": {
      "type": "string",
      "format": "date-time"
    },
    "manifest_hash": {
      "type": "string",
      "pattern": "^sha256:[a-f0-9]{64}$",
      "description": "SHA256 hash of manifest.json"
    },
    "files_hash": {
      "type": "string",
      "pattern": "^sha256:[a-f0-9]{64}$",
      "description": "SHA256 hash of sorted file hashes"
    },
    "signed_data": {
      "type": "string",
      "description": "Base64-encoded canonical data that was signed"
    },
    "signature": {
      "type": "string",
      "description": "Base64-encoded Ed25519 signature"
    }
  }
}
```

## Schema Validation Code

```python
# app/certificator/schemas/validator.py
import json
from pathlib import Path
from typing import Any
import jsonschema
from jsonschema import Draft202012Validator

SCHEMA_DIR = Path(__file__).parent

def load_schema(schema_name: str) -> dict:
    """Load a JSON schema from the schemas directory."""
    schema_path = SCHEMA_DIR / f"{schema_name}.schema.json"
    with open(schema_path, "r") as f:
        return json.load(f)

def validate_manifest(data: dict) -> list[str]:
    """Validate a manifest against the schema. Returns list of errors."""
    schema = load_schema("manifest")
    return _validate(data, schema)

def validate_inventory(data: dict) -> list[str]:
    """Validate inventory data against the schema."""
    schema = load_schema("inventory")
    return _validate(data, schema)

def validate_test_result(data: dict) -> list[str]:
    """Validate a test result against the schema."""
    schema = load_schema("test_result")
    return _validate(data, schema)

def validate_config(data: dict) -> list[str]:
    """Validate configuration against the schema."""
    schema = load_schema("config")
    return _validate(data, schema)

def _validate(data: dict, schema: dict) -> list[str]:
    """Validate data against a JSON schema. Returns list of error messages."""
    validator = Draft202012Validator(schema)
    errors = []
    for error in sorted(validator.iter_errors(data), key=lambda e: str(e.path)):
        path = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{path}: {error.message}")
    return errors

def is_valid_manifest(data: dict) -> bool:
    """Check if manifest is valid."""
    return len(validate_manifest(data)) == 0

def is_valid_test_result(data: dict) -> bool:
    """Check if test result is valid."""
    return len(validate_test_result(data)) == 0
```

## Example Valid Documents

### Complete manifest.json Example

```json
{
  "schema_version": "1.0.0",
  "manifest_id": "550e8400-e29b-41d4-a716-446655440000",
  "generated_at": "2026-01-12T14:30:00Z",
  "site_id": "SITE01",
  "machine_id": {
    "serial_number": "ABC123456",
    "uuid": "4C4C4544-0044-3610-8046-B4C04F564D31",
    "asset_tag": "ASSET-001",
    "hostname": "certificator-live"
  },
  "operator_id": "jsmith",
  "profile_id": "quick",
  "profile_name": "Quick Test",
  "overall_status": "PASS",
  "test_start_time": "2026-01-12T14:25:00Z",
  "test_end_time": "2026-01-12T14:30:00Z",
  "total_duration_seconds": 300.5,
  "inventory_ref": "inventory.json",
  "tests": [
    {
      "test_id": "cpu_info",
      "test_name": "CPU Information",
      "status": "PASS",
      "duration_seconds": 0.5,
      "result_ref": "tests/cpu_info.json"
    },
    {
      "test_id": "storage_smart",
      "test_name": "Storage SMART Health",
      "status": "PASS",
      "duration_seconds": 2.3,
      "result_ref": "tests/storage_smart.json"
    }
  ],
  "files": {
    "manifest.json": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "inventory.json": "a1b2c3d4e5f6789012345678901234567890123456789012345678901234abcd",
    "tests/cpu_info.json": "b2c3d4e5f6789012345678901234567890123456789012345678901234abcde",
    "tests/storage_smart.json": "c3d4e5f6789012345678901234567890123456789012345678901234abcdef",
    "logs/structured.log": "d4e5f6789012345678901234567890123456789012345678901234abcdef01",
    "logs/plain.log": "e5f6789012345678901234567890123456789012345678901234abcdef0123",
    "certificate.pdf": "f6789012345678901234567890123456789012345678901234abcdef012345"
  },
  "certificator_version": "1.0.0",
  "boot_mode": "pxe",
  "network_available": true,
  "upload_status": "uploaded"
}
```

