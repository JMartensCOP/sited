# Certificate Specification

## Bundle Structure

The certificate bundle is a ZIP archive with deterministic naming and contents.

### Naming Convention

```
<date>-<site>-<serial_or_uuid>-<profile>-<result>.zip
```

| Component | Format | Example |
|-----------|--------|---------|
| date | YYYY-MM-DD | 2026-01-12 |
| site | SITE_ID (uppercase) | SITE01 |
| serial_or_uuid | Serial number or UUID | ABC123 or 4C4C4544-... |
| profile | Profile ID | quick |
| result | Overall status | PASS |

**Examples:**
- `2026-01-12-SITE01-ABC123456-quick-PASS.zip`
- `2026-01-12-SITE01-4C4C4544-full-FAIL.zip`
- `2026-01-12-OFFLINE-UNKNOWN-diag-WARN.zip`

### Archive Contents

```
2026-01-12-SITE01-ABC123456-quick-PASS.zip
├── manifest.json              # Top-level manifest (signed)
├── inventory.json             # Hardware inventory
├── tests/                     # Individual test results
│   ├── cpu_info.json
│   ├── cpu_stress_quick.json
│   ├── ram_info.json
│   ├── ram_quick.json
│   ├── storage_smart.json
│   ├── storage_info.json
│   ├── network_info.json
│   ├── network_link.json
│   └── usb_enumerate.json
├── logs/
│   ├── structured.log         # JSON-lines structured log
│   └── plain.log              # Human-readable log
├── certificate.pdf            # Printable certificate
├── signature.json             # Signature metadata
└── publickey.pem              # Public key (for verification)
```

## PDF Certificate Specification

### Page Layout

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                   │
│    ╔══════════════════════════════════════════════════════════╗  │
│    ║        HARDWARE CERTIFICATION REPORT                      ║  │
│    ╚══════════════════════════════════════════════════════════╝  │
│                                                                   │
│    ┌─────────────────────────────────────────────┬────────────┐  │
│    │  System: Dell OptiPlex 7090                 │            │  │
│    │  Serial: ABC123456                          │   [QR]     │  │
│    │  UUID: 4C4C4544-0044-3610-8046-B4C04F564D31 │   CODE     │  │
│    │  Date: 2026-01-12 14:30:00 UTC              │            │  │
│    │  Site: SITE01 - Main Warehouse              │            │  │
│    │  Profile: Quick Test                        │            │  │
│    └─────────────────────────────────────────────┴────────────┘  │
│                                                                   │
│    ┌──────────────────────────────────────────────────────────┐  │
│    │  OVERALL RESULT:   ████  PASS  ████                      │  │
│    └──────────────────────────────────────────────────────────┘  │
│                                                                   │
│    ═══════════════════════════════════════════════════════════   │
│    SYSTEM INVENTORY                                               │
│    ═══════════════════════════════════════════════════════════   │
│                                                                   │
│    CPU:     Intel Core i7-10700 @ 2.90GHz (8 cores, 16 threads)  │
│    RAM:     32 GB DDR4-3200 (2x16GB)                             │
│    Storage: Samsung SSD 980 PRO 1TB (NVMe)                       │
│             WDC WD10EZEX 1TB (SATA)                               │
│    GPU:     Intel UHD Graphics 630                                │
│    Network: Intel I219-LM Gigabit (Link: UP, 1000 Mbps)          │
│                                                                   │
│    ═══════════════════════════════════════════════════════════   │
│    TEST RESULTS                                                   │
│    ═══════════════════════════════════════════════════════════   │
│                                                                   │
│    ┌─────────────────────┬────────┬──────────┬─────────────────┐ │
│    │ Test                │ Status │ Duration │ Details         │ │
│    ├─────────────────────┼────────┼──────────┼─────────────────┤ │
│    │ CPU Information     │ ✓ PASS │ 0.5s     │ 8C/16T detected │ │
│    │ CPU Quick Stress    │ ✓ PASS │ 60.2s    │ Completed OK    │ │
│    │ RAM Information     │ ✓ PASS │ 0.3s     │ 32 GB detected  │ │
│    │ RAM Quick Test      │ ✓ PASS │ 62.1s    │ 128 MB tested   │ │
│    │ Storage SMART       │ ✓ PASS │ 2.3s     │ Health: OK      │ │
│    │ Storage Information │ ✓ PASS │ 0.8s     │ 2 devices       │ │
│    │ Network Information │ ✓ PASS │ 0.4s     │ 1 NIC detected  │ │
│    │ Network Link        │ ✓ PASS │ 0.2s     │ Link UP         │ │
│    │ USB Enumerate       │ ✓ PASS │ 0.5s     │ 6 devices       │ │
│    └─────────────────────┴────────┴──────────┴─────────────────┘ │
│                                                                   │
│    Total Duration: 5 min 7 sec                                    │
│    Tests Passed: 9/9  |  Warnings: 0  |  Errors: 0               │
│                                                                   │
│    ═══════════════════════════════════════════════════════════   │
│    VERIFICATION                                                   │
│    ═══════════════════════════════════════════════════════════   │
│                                                                   │
│    Bundle ID: 550e8400-e29b-41d4-a716-446655440000                │
│    Signed by: SITE01-KEY-2026 (Ed25519)                          │
│    Signature: base64...                                           │
│                                                                   │
│    To verify: cert-verify 2026-01-12-SITE01-ABC123456-quick.zip  │
│    Or scan QR code to verify online                               │
│                                                                   │
│    ───────────────────────────────────────────────────────────   │
│    Generated by Certificator v1.0.0 | https://certificator.local │
│    This document is machine-generated and cryptographically       │
│    signed. Any modification invalidates the signature.            │
│    ───────────────────────────────────────────────────────────   │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

### QR Code Contents

The QR code encodes a URL for online verification:

```
https://certificator.local/verify?id=550e8400-e29b-41d4-a716-446655440000
```

Or for offline-capable verification, a compact JSON:

```json
{
  "v": 1,
  "id": "550e8400",
  "site": "SITE01",
  "serial": "ABC123456",
  "date": "2026-01-12",
  "status": "PASS",
  "hash": "e3b0c44298fc1c14"
}
```

### PDF Generation Code

```python
# app/certificator/certificate/pdf.py
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
)
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing

from ..core.models import TestStatus


def generate_certificate_pdf(
    manifest: dict,
    inventory: dict,
    test_results: list[dict],
    qr_data: str,
    output_path: Path | None = None
) -> bytes:
    """Generate a PDF certificate from test results."""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=15*mm,
        bottomMargin=15*mm
    )
    
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=10*mm,
        alignment=1  # Center
    )
    story.append(Paragraph("HARDWARE CERTIFICATION REPORT", title_style))
    
    # System info + QR code table
    system_info = inventory.get("system", {})
    machine_id = manifest.get("machine_id", {})
    
    qr = QrCodeWidget(qr_data)
    qr_drawing = Drawing(40*mm, 40*mm)
    qr_drawing.add(qr)
    
    info_data = [
        [f"System: {system_info.get('manufacturer', 'Unknown')} {system_info.get('product_name', '')}", qr_drawing],
        [f"Serial: {machine_id.get('serial_number', 'Unknown')}", ""],
        [f"UUID: {machine_id.get('uuid', 'Unknown')}", ""],
        [f"Date: {manifest.get('generated_at', 'Unknown')}", ""],
        [f"Site: {manifest.get('site_id', 'Unknown')}", ""],
        [f"Profile: {manifest.get('profile_name', manifest.get('profile_id', 'Unknown'))}", ""],
    ]
    
    info_table = Table(info_data, colWidths=[120*mm, 45*mm])
    info_table.setStyle(TableStyle([
        ('SPAN', (1, 0), (1, 5)),  # QR code spans all rows
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10*mm))
    
    # Overall status
    status = manifest.get("overall_status", "UNKNOWN")
    status_color = {
        "PASS": colors.green,
        "FAIL": colors.red,
        "WARN": colors.orange,
        "ERROR": colors.red,
    }.get(status, colors.gray)
    
    status_style = ParagraphStyle(
        'Status',
        parent=styles['Heading1'],
        fontSize=20,
        alignment=1,
        textColor=status_color
    )
    story.append(Paragraph(f"OVERALL RESULT: {status}", status_style))
    story.append(Spacer(1, 10*mm))
    
    # Inventory summary
    story.append(Paragraph("SYSTEM INVENTORY", styles['Heading2']))
    
    cpu = inventory.get("cpu", {})
    memory = inventory.get("memory", {})
    storage = inventory.get("storage", {})
    network = inventory.get("network", {})
    
    inv_lines = [
        f"CPU: {cpu.get('model_name', 'Unknown')} ({cpu.get('total_cores', '?')} cores, {cpu.get('total_threads', '?')} threads)",
        f"RAM: {memory.get('total_human', 'Unknown')} ({memory.get('slots_populated', '?')} module(s))",
    ]
    
    for dev in storage.get("devices", [])[:3]:
        inv_lines.append(f"Storage: {dev.get('model', 'Unknown')} {dev.get('size_human', '')}")
    
    for iface in network.get("interfaces", [])[:2]:
        if not iface.get("is_virtual", True):
            inv_lines.append(f"Network: {iface.get('name', 'Unknown')} ({iface.get('speed_mbps', '?')} Mbps)")
    
    for line in inv_lines:
        story.append(Paragraph(line, styles['Normal']))
    
    story.append(Spacer(1, 10*mm))
    
    # Test results table
    story.append(Paragraph("TEST RESULTS", styles['Heading2']))
    
    test_data = [["Test", "Status", "Duration", "Details"]]
    for test in test_results:
        status_symbol = {
            "PASS": "✓",
            "FAIL": "✗",
            "WARN": "⚠",
            "ERROR": "✗",
            "SKIPPED": "○"
        }.get(test.get("status", ""), "?")
        
        test_data.append([
            test.get("test_name", test.get("test_id", "Unknown")),
            f"{status_symbol} {test.get('status', 'UNKNOWN')}",
            f"{test.get('duration_seconds', 0):.1f}s",
            test.get("details", "")[:40]
        ])
    
    test_table = Table(test_data, colWidths=[50*mm, 25*mm, 25*mm, 60*mm])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (2, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)]),
    ]))
    story.append(test_table)
    story.append(Spacer(1, 10*mm))
    
    # Summary
    total_tests = len(test_results)
    passed = sum(1 for t in test_results if t.get("status") == "PASS")
    warnings = sum(1 for t in test_results if t.get("status") == "WARN")
    errors = sum(1 for t in test_results if t.get("status") in ("FAIL", "ERROR"))
    
    total_duration = manifest.get("total_duration_seconds", 0)
    duration_str = f"{int(total_duration // 60)} min {int(total_duration % 60)} sec"
    
    story.append(Paragraph(
        f"Total Duration: {duration_str} | "
        f"Tests Passed: {passed}/{total_tests} | "
        f"Warnings: {warnings} | Errors: {errors}",
        styles['Normal']
    ))
    story.append(Spacer(1, 10*mm))
    
    # Verification info
    story.append(Paragraph("VERIFICATION", styles['Heading2']))
    story.append(Paragraph(f"Bundle ID: {manifest.get('manifest_id', 'Unknown')}", styles['Normal']))
    story.append(Paragraph(f"Certificator Version: {manifest.get('certificator_version', 'Unknown')}", styles['Normal']))
    story.append(Spacer(1, 5*mm))
    
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey
    )
    story.append(Paragraph(
        "Generated by Certificator | This document is cryptographically signed. "
        "Any modification invalidates the signature.",
        footer_style
    ))
    
    doc.build(story)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    if output_path:
        output_path.write_bytes(pdf_bytes)
    
    return pdf_bytes
```

## Signing Procedure

### What Gets Signed

The signature covers:
1. The canonical manifest.json content (sorted keys, no extra whitespace)
2. SHA256 hashes of all files in the bundle (except signature.json itself)

### Canonical Signing Data Format

```python
def create_signing_data(manifest: dict, file_hashes: dict[str, str]) -> bytes:
    """Create the canonical data to be signed."""
    
    # 1. Canonicalize manifest (sorted keys, no whitespace)
    canonical_manifest = json.dumps(
        manifest, 
        sort_keys=True, 
        separators=(',', ':'),
        ensure_ascii=False
    )
    manifest_hash = hashlib.sha256(canonical_manifest.encode('utf-8')).hexdigest()
    
    # 2. Create sorted hash list (excluding signature.json)
    sorted_hashes = sorted(
        (k, v) for k, v in file_hashes.items() 
        if k != 'signature.json'
    )
    hash_string = '\n'.join(f"{h}  {f}" for f, h in sorted_hashes)
    files_hash = hashlib.sha256(hash_string.encode('utf-8')).hexdigest()
    
    # 3. Combine into signing data
    signing_data = f"certificator-v1\n{manifest_hash}\n{files_hash}".encode('utf-8')
    
    return signing_data
```

### Signing Code

```python
# app/certificator/certificate/signer.py
import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from nacl.signing import SigningKey, VerifyKey
from nacl.encoding import Base64Encoder


def generate_keypair() -> tuple[bytes, bytes]:
    """Generate a new Ed25519 keypair. Returns (private_key, public_key)."""
    signing_key = SigningKey.generate()
    verify_key = signing_key.verify_key
    return bytes(signing_key), bytes(verify_key)


def sign_bundle(
    manifest: dict,
    file_hashes: dict[str, str],
    private_key: bytes,
    key_id: str
) -> dict:
    """Sign a certificate bundle and return signature metadata."""
    
    # Create canonical signing data
    canonical_manifest = json.dumps(manifest, sort_keys=True, separators=(',', ':'))
    manifest_hash = hashlib.sha256(canonical_manifest.encode('utf-8')).hexdigest()
    
    sorted_hashes = sorted((k, v) for k, v in file_hashes.items() if k != 'signature.json')
    hash_string = '\n'.join(f"{h}  {f}" for f, h in sorted_hashes)
    files_hash = hashlib.sha256(hash_string.encode('utf-8')).hexdigest()
    
    signing_data = f"certificator-v1\n{manifest_hash}\n{files_hash}".encode('utf-8')
    
    # Sign
    signing_key = SigningKey(private_key)
    signed = signing_key.sign(signing_data)
    signature = base64.b64encode(signed.signature).decode('ascii')
    
    # Get public key
    verify_key = signing_key.verify_key
    public_key = base64.b64encode(bytes(verify_key)).decode('ascii')
    
    return {
        "version": "1.0",
        "algorithm": "Ed25519",
        "key_id": key_id,
        "public_key": public_key,
        "signed_at": datetime.now(timezone.utc).isoformat(),
        "manifest_hash": f"sha256:{manifest_hash}",
        "files_hash": f"sha256:{files_hash}",
        "signed_data": base64.b64encode(signing_data).decode('ascii'),
        "signature": signature
    }


def verify_signature(signature_data: dict, public_key: bytes | None = None) -> tuple[bool, str]:
    """Verify a signature. Returns (is_valid, message)."""
    
    try:
        # Get public key
        if public_key is None:
            public_key = base64.b64decode(signature_data["public_key"])
        
        verify_key = VerifyKey(public_key)
        
        # Get signature and signed data
        signature = base64.b64decode(signature_data["signature"])
        signed_data = base64.b64decode(signature_data["signed_data"])
        
        # Verify
        verify_key.verify(signed_data, signature)
        return True, "Signature valid"
        
    except Exception as e:
        return False, f"Signature verification failed: {e}"


def verify_bundle(bundle_path: Path, trusted_keys: dict[str, bytes] | None = None) -> tuple[bool, str]:
    """Verify a complete bundle. Returns (is_valid, message)."""
    
    import zipfile
    
    with zipfile.ZipFile(bundle_path, 'r') as zf:
        # Read signature
        try:
            sig_data = json.loads(zf.read('signature.json'))
        except KeyError:
            return False, "No signature.json found in bundle"
        
        # Read manifest
        try:
            manifest = json.loads(zf.read('manifest.json'))
        except KeyError:
            return False, "No manifest.json found in bundle"
        
        # Verify file hashes
        expected_hashes = manifest.get("files", {})
        for filename, expected_hash in expected_hashes.items():
            if filename == 'signature.json':
                continue
            try:
                content = zf.read(filename)
                actual_hash = hashlib.sha256(content).hexdigest()
                if actual_hash != expected_hash:
                    return False, f"Hash mismatch for {filename}"
            except KeyError:
                return False, f"Missing file: {filename}"
        
        # Get public key
        key_id = sig_data.get("key_id")
        if trusted_keys and key_id in trusted_keys:
            public_key = trusted_keys[key_id]
        else:
            # Use embedded public key (less secure)
            public_key = base64.b64decode(sig_data["public_key"])
        
        # Verify signature
        return verify_signature(sig_data, public_key)
```

## Verification Procedure

### CLI Verification

```bash
# Using the bundled verifier
cert-verify /path/to/bundle.zip

# With specific public key
cert-verify --key /path/to/site01.pub /path/to/bundle.zip

# Verbose output
cert-verify -v /path/to/bundle.zip
```

### Verification Output

```
$ cert-verify 2026-01-12-SITE01-ABC123456-quick-PASS.zip

╔════════════════════════════════════════════════════════════╗
║              CERTIFICATE VERIFICATION REPORT                ║
╚════════════════════════════════════════════════════════════╝

Bundle: 2026-01-12-SITE01-ABC123456-quick-PASS.zip

✓ Signature valid
  Algorithm: Ed25519
  Key ID: SITE01-KEY-2026
  Signed at: 2026-01-12T14:30:00Z

✓ All file hashes verified (12 files)

✓ Manifest schema valid

Certificate Details:
  Machine Serial: ABC123456
  Site: SITE01
  Profile: Quick Test
  Result: PASS
  Date: 2026-01-12

══════════════════════════════════════════════════════════════
VERIFICATION RESULT: ✓ VALID
══════════════════════════════════════════════════════════════
```

### Web Verification

The server provides a `/verify` endpoint that accepts:
1. Bundle file upload
2. QR code data (manifest ID lookup)

Returns JSON:
```json
{
  "valid": true,
  "message": "Signature valid",
  "manifest_id": "550e8400-e29b-41d4-a716-446655440000",
  "site_id": "SITE01",
  "machine_serial": "ABC123456",
  "overall_status": "PASS",
  "generated_at": "2026-01-12T14:30:00Z",
  "key_id": "SITE01-KEY-2026",
  "key_trusted": true
}
```

