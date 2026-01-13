"""Ed25519 signing for certificate bundles."""

import base64
import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from nacl.signing import SigningKey, VerifyKey
from nacl.encoding import Base64Encoder


def generate_keypair() -> tuple[bytes, bytes]:
    """Generate a new Ed25519 keypair. Returns (private_key, public_key)."""
    signing_key = SigningKey.generate()
    verify_key = signing_key.verify_key
    return bytes(signing_key), bytes(verify_key)


def sign_bundle(
    manifest: dict[str, Any],
    file_hashes: dict[str, str],
    private_key: bytes,
    key_id: str
) -> dict[str, Any]:
    """Sign a certificate bundle and return signature metadata.
    
    Args:
        manifest: The manifest dictionary.
        file_hashes: Dictionary mapping filename to SHA256 hash.
        private_key: Ed25519 private key bytes.
        key_id: Identifier for the signing key.
        
    Returns:
        Signature metadata dictionary.
    """
    # Create canonical manifest
    canonical_manifest = json.dumps(manifest, sort_keys=True, separators=(',', ':'))
    manifest_hash = hashlib.sha256(canonical_manifest.encode('utf-8')).hexdigest()
    
    # Create sorted hash list (excluding signature.json)
    sorted_hashes = sorted(
        (k, v) for k, v in file_hashes.items() 
        if k != 'signature.json'
    )
    hash_string = '\n'.join(f"{h}  {f}" for f, h in sorted_hashes)
    files_hash = hashlib.sha256(hash_string.encode('utf-8')).hexdigest()
    
    # Create signing data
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


def verify_signature(signature_data: dict[str, Any], public_key: bytes | None = None) -> tuple[bool, str]:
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

