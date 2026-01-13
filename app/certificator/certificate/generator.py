"""Certificate bundle generator."""

import hashlib
import json
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import structlog

from .. import __version__
from .pdf import generate_certificate_pdf
from .signer import sign_bundle

log = structlog.get_logger()


async def generate_certificate_bundle(
    config: dict[str, Any],
    inventory: dict[str, Any],
    test_results: list[dict[str, Any]],
    output_dir: Path,
) -> Path:
    """Generate a complete certificate bundle.
    
    Args:
        config: Application configuration.
        inventory: Hardware inventory.
        test_results: List of test result dictionaries.
        output_dir: Directory to create bundle in.
        
    Returns:
        Path to the created bundle ZIP file.
    """
    log.info("Generating certificate bundle...")
    
    # Create bundle directory
    bundle_id = str(uuid.uuid4())
    bundle_dir = output_dir / "bundle"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (bundle_dir / "tests").mkdir(exist_ok=True)
    (bundle_dir / "logs").mkdir(exist_ok=True)
    
    # Save inventory
    inventory_path = bundle_dir / "inventory.json"
    inventory_path.write_text(json.dumps(inventory, indent=2))
    
    # Save test results
    for result in test_results:
        test_path = bundle_dir / "tests" / f"{result['test_id']}.json"
        test_path.write_text(json.dumps(result, indent=2))
    
    # Create manifest
    machine_id = inventory.get("machine_id", {})
    overall_status = _calculate_overall_status(test_results)
    total_duration = sum(r.get("duration_seconds", 0) for r in test_results)
    
    manifest = {
        "schema_version": "1.0.0",
        "manifest_id": bundle_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "site_id": config.get("site_id", "DEFAULT"),
        "machine_id": {
            "serial_number": machine_id.get("serial_number", "Unknown"),
            "uuid": machine_id.get("uuid", "Unknown"),
            "asset_tag": machine_id.get("asset_tag"),
            "hostname": inventory.get("system", {}).get("hostname", "certificator-live"),
        },
        "operator_id": config.get("operator_id"),
        "profile_id": config.get("profile", "quick"),
        "profile_name": _get_profile_name(config.get("profile", "quick")),
        "overall_status": overall_status,
        "test_start_time": test_results[0].get("started_at") if test_results else None,
        "test_end_time": test_results[-1].get("ended_at") if test_results else None,
        "total_duration_seconds": total_duration,
        "inventory_ref": "inventory.json",
        "tests": [
            {
                "test_id": r["test_id"],
                "test_name": r.get("test_name", r["test_id"]),
                "status": r.get("status", "UNKNOWN"),
                "duration_seconds": r.get("duration_seconds", 0),
                "result_ref": f"tests/{r['test_id']}.json",
            }
            for r in test_results
        ],
        "certificator_version": __version__,
        "boot_mode": "pxe",  # TODO: detect actual boot mode
        "network_available": not config.get("offline_mode", False),
        "upload_status": "pending",
    }
    
    manifest_path = bundle_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    
    # Generate PDF
    qr_data = f"https://certificator.local/verify?id={bundle_id}"
    pdf_bytes = generate_certificate_pdf(
        manifest=manifest,
        inventory=inventory,
        test_results=test_results,
        qr_data=qr_data,
    )
    pdf_path = bundle_dir / "certificate.pdf"
    pdf_path.write_bytes(pdf_bytes)
    
    # Calculate file hashes
    file_hashes = {}
    for file_path in bundle_dir.rglob("*"):
        if file_path.is_file() and file_path.name != "signature.json":
            rel_path = file_path.relative_to(bundle_dir)
            content = file_path.read_bytes()
            file_hashes[str(rel_path)] = hashlib.sha256(content).hexdigest()
    
    manifest["files"] = file_hashes
    
    # Sign bundle
    signing_key = config.get("signing", {}).get("private_key")
    key_id = config.get("signing", {}).get("key_id", "DEFAULT-KEY")
    
    if signing_key:
        import base64
        private_key_bytes = base64.b64decode(signing_key)
        signature_data = sign_bundle(manifest, file_hashes, private_key_bytes, key_id)
        signature_path = bundle_dir / "signature.json"
        signature_path.write_text(json.dumps(signature_data, indent=2))
        
        # Add signature hash
        sig_content = signature_path.read_bytes()
        file_hashes["signature.json"] = hashlib.sha256(sig_content).hexdigest()
    else:
        log.warning("No signing key provided, bundle will be unsigned")
    
    # Save public key
    public_key = config.get("signing", {}).get("public_key")
    if public_key:
        pubkey_path = bundle_dir / "publickey.pem"
        pubkey_path.write_text(f"-----BEGIN PUBLIC KEY-----\n{public_key}\n-----END PUBLIC KEY-----\n")
    
    # Create logs (placeholder)
    (bundle_dir / "logs" / "structured.log").write_text("")
    (bundle_dir / "logs" / "plain.log").write_text("")
    
    # Create ZIP bundle
    serial = machine_id.get("serial_number", "UNKNOWN")
    site_id = config.get("site_id", "DEFAULT")
    profile = config.get("profile", "quick")
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    zip_filename = f"{date_str}-{site_id}-{serial}-{profile}-{overall_status}.zip"
    zip_path = output_dir / zip_filename
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path in bundle_dir.rglob("*"):
            if file_path.is_file():
                rel_path = file_path.relative_to(bundle_dir)
                zf.write(file_path, rel_path)
    
    log.info("Certificate bundle created", path=str(zip_path))
    
    return zip_path


def _calculate_overall_status(test_results: list[dict[str, Any]]) -> str:
    """Calculate overall status from test results."""
    if not test_results:
        return "INCOMPLETE"
    
    statuses = [r.get("status", "ERROR") for r in test_results]
    
    if "FAIL" in statuses or "ERROR" in statuses:
        return "FAIL"
    elif "WARN" in statuses:
        return "WARN"
    elif all(s in ("PASS", "SKIPPED") for s in statuses):
        return "PASS"
    else:
        return "INCOMPLETE"


def _get_profile_name(profile_id: str) -> str:
    """Get human-readable profile name."""
    profiles = {
        "quick": "Quick Test",
        "full": "Full Test",
        "diag": "Diagnostics Only",
    }
    return profiles.get(profile_id, profile_id)

