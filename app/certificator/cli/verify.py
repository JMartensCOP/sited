"""Certificate verification CLI."""

import argparse
import base64
import hashlib
import json
import sys
import zipfile
from pathlib import Path

from nacl.signing import VerifyKey

from ..certificate.signer import verify_signature


def main():
    """CLI entry point for certificate verification."""
    parser = argparse.ArgumentParser(
        prog="cert-verify",
        description="Verify Certificator certificate bundle",
    )
    parser.add_argument(
        "bundle",
        type=Path,
        help="Path to certificate bundle ZIP file",
    )
    parser.add_argument(
        "--key",
        type=Path,
        help="Path to public key file (optional, uses embedded key if not provided)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output",
    )
    
    args = parser.parse_args()
    
    if not args.bundle.exists():
        print(f"Error: Bundle not found: {args.bundle}", file=sys.stderr)
        sys.exit(1)
    
    # Verify bundle
    is_valid, message = verify_bundle(args.bundle, args.key)
    
    if args.verbose:
        print_bundle_info(args.bundle)
    
    if is_valid:
        print("✓ Signature valid")
        print(f"  {message}")
        sys.exit(0)
    else:
        print("✗ Signature verification failed")
        print(f"  {message}")
        sys.exit(1)


def verify_bundle(bundle_path: Path, public_key_path: Path | None = None) -> tuple[bool, str]:
    """Verify a complete bundle.
    
    Returns:
        (is_valid, message) tuple.
    """
    try:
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
            if public_key_path and public_key_path.exists():
                # Read from file
                key_content = public_key_path.read_text()
                # Extract base64 from PEM or use as-is
                if "BEGIN" in key_content:
                    lines = [l for l in key_content.split("\n") if l and not l.startswith("-")]
                    public_key = base64.b64decode("".join(lines))
                else:
                    public_key = base64.b64decode(key_content.strip())
            else:
                # Use embedded public key
                public_key = base64.b64decode(sig_data["public_key"])
            
            # Verify signature
            return verify_signature(sig_data, public_key)
            
    except Exception as e:
        return False, f"Verification error: {e}"


def print_bundle_info(bundle_path: Path):
    """Print bundle information."""
    try:
        with zipfile.ZipFile(bundle_path, 'r') as zf:
            manifest = json.loads(zf.read('manifest.json'))
            
            print("\nCertificate Details:")
            print(f"  Machine Serial: {manifest.get('machine_id', {}).get('serial_number', 'Unknown')}")
            print(f"  Site: {manifest.get('site_id', 'Unknown')}")
            print(f"  Profile: {manifest.get('profile_name', 'Unknown')}")
            print(f"  Result: {manifest.get('overall_status', 'Unknown')}")
            print(f"  Date: {manifest.get('generated_at', 'Unknown')}")
    except Exception:
        pass

