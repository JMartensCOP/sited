# Key Management Guide

## Overview

Certificator uses Ed25519 digital signatures to ensure certificate authenticity and integrity. This document covers key generation, storage, distribution, rotation, and compromise response.

## Key Types

| Key Type | Purpose | Storage | Lifetime |
|----------|---------|---------|----------|
| Site Signing Key | Sign certificate bundles | HSM/USB/Server | 1-2 years |
| Site Public Key | Verify signatures | Embedded in ISO, Server | Matches private key |
| Upload Token | Authenticate uploads | Server database | 90 days recommended |
| TLS Certificate | Encrypt communications | Server | 1 year |

## Key Generation

### Generate Ed25519 Keypair

```python
#!/usr/bin/env python3
# tools/keygen.py
"""Generate Ed25519 keypair for Certificator signing."""

import argparse
import base64
import os
import sys
from datetime import datetime
from pathlib import Path

from nacl.signing import SigningKey


def generate_keypair(key_id: str, output_dir: Path):
    """Generate a new Ed25519 keypair."""
    
    # Generate keys
    signing_key = SigningKey.generate()
    verify_key = signing_key.verify_key
    
    # Encode
    private_key_bytes = bytes(signing_key)
    public_key_bytes = bytes(verify_key)
    
    private_key_b64 = base64.b64encode(private_key_bytes).decode('ascii')
    public_key_b64 = base64.b64encode(public_key_bytes).decode('ascii')
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Write private key (keep secure!)
    private_key_path = output_dir / f"{key_id}.key"
    private_key_path.write_text(f"""\
# Certificator Ed25519 Private Key
# Key ID: {key_id}
# Generated: {datetime.utcnow().isoformat()}Z
# WARNING: Keep this file secure! Do not commit to version control.

{private_key_b64}
""")
    private_key_path.chmod(0o600)
    
    # Write public key
    public_key_path = output_dir / f"{key_id}.pub"
    public_key_path.write_text(f"""\
# Certificator Ed25519 Public Key
# Key ID: {key_id}
# Generated: {datetime.utcnow().isoformat()}Z

{public_key_b64}
""")
    
    # Write combined JSON (for server import)
    import json
    combined_path = output_dir / f"{key_id}.json"
    combined_path.write_text(json.dumps({
        "key_id": key_id,
        "algorithm": "Ed25519",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "public_key": public_key_b64,
        # Private key NOT included in JSON by default
    }, indent=2))
    
    print(f"Generated keypair for: {key_id}")
    print(f"  Private key: {private_key_path}")
    print(f"  Public key:  {public_key_path}")
    print(f"  JSON:        {combined_path}")
    print()
    print(f"Public key (base64): {public_key_b64}")
    print()
    print("⚠️  Keep the private key (.key file) secure!")
    print("⚠️  Never commit private keys to version control!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate Certificator signing keypair")
    parser.add_argument("key_id", help="Key identifier (e.g., SITE01-KEY-2026)")
    parser.add_argument("-o", "--output", type=Path, default=Path("./keys"),
                        help="Output directory (default: ./keys)")
    
    args = parser.parse_args()
    generate_keypair(args.key_id, args.output)
```

### Command Line Usage

```bash
# Generate a new keypair
python tools/keygen.py SITE01-KEY-2026

# Output:
# Generated keypair for: SITE01-KEY-2026
#   Private key: ./keys/SITE01-KEY-2026.key
#   Public key:  ./keys/SITE01-KEY-2026.pub
#   JSON:        ./keys/SITE01-KEY-2026.json
#
# Public key (base64): MCowBQYDK2VwAyEA...
```

## Key Storage Options

### Option 1: Server-Hosted Keys (Simplest)

**Pros:**
- Simple deployment
- Keys fetched at boot time
- Easy rotation

**Cons:**
- Requires network at boot
- Server compromise exposes keys
- Not suitable for high-security environments

**Implementation:**
```yaml
# Server stores private key encrypted at rest
# Client fetches key via authenticated HTTPS at boot
# Key only exists in RAM on target machine
```

**Boot Parameter:**
```
cert_key_source=server cert_server=https://certificator.local:8443
```

### Option 2: Kernel Command Line (Moderate)

**Pros:**
- Works offline after initial boot
- Key in RAM only
- Can be encrypted

**Cons:**
- Key visible in boot logs if not encrypted
- Requires secure boot infrastructure
- Complex to update

**Implementation:**
```
# Base64-encoded, optionally encrypted with site password
cert_key=base64_encoded_private_key
cert_key_encrypted=true
cert_key_password=... (prompted or from USB)
```

### Option 3: USB Config Key (Most Secure)

**Pros:**
- Physically controlled
- Works completely offline
- Easy to revoke (destroy USB)
- Can require physical presence

**Cons:**
- Requires USB stick per site
- Can be lost/stolen
- Manual process

**Implementation:**
```
# USB drive with label "CERT-KEY" containing:
/CERT-KEY/
├── site.json         # Site configuration
├── private.key       # Ed25519 private key
└── public.key        # Ed25519 public key

# Auto-detected at boot, mounted read-only
# Key loaded into RAM, USB can be removed
```

**Detection Script:**
```bash
#!/bin/bash
# Find and mount config USB
USB_LABEL="CERT-KEY"
USB_MOUNT="/run/cert-key"

for dev in /dev/disk/by-label/*; do
    if [ "$(basename $dev)" = "$USB_LABEL" ]; then
        mkdir -p "$USB_MOUNT"
        mount -o ro "$dev" "$USB_MOUNT"
        echo "Config USB mounted at $USB_MOUNT"
        exit 0
    fi
done

echo "No config USB found"
exit 1
```

### Option 4: Embedded in ISO (Least Flexible)

**Pros:**
- Self-contained
- Works completely offline
- Simple deployment

**Cons:**
- Key rotation requires new ISO
- ISO must be treated as sensitive
- All machines use same key

**Not Recommended** for production due to inflexibility.

## Recommended Setup by Environment

### Small Site (< 50 machines)
- **Key Storage**: Server-hosted
- **Key ID**: `SITE-KEY-YYYY`
- **Rotation**: Annual
- **Backup**: Encrypted USB stored in safe

### Medium Site (50-500 machines)
- **Key Storage**: USB config key
- **Key ID**: `SITE-KEY-YYYY-QN` (quarterly)
- **Rotation**: Quarterly
- **Backup**: Multiple encrypted USBs in separate locations

### High-Security Environment
- **Key Storage**: Hardware Security Module (HSM)
- **Key ID**: `SITE-HSM-YYYY-MM`
- **Rotation**: Monthly
- **Backup**: HSM key backup procedures

## Key Rotation Procedure

### Planning Rotation

```
Timeline for key rotation:
1. T-30 days: Generate new keypair
2. T-14 days: Deploy new public key to verification systems
3. T-7 days:  Test new key with sample certificates
4. T-0:       Switch to new signing key
5. T+30 days: Old key marked as "verification only"
6. T+365 days: Old key fully retired
```

### Rotation Steps

```bash
# 1. Generate new keypair
python tools/keygen.py SITE01-KEY-2026-Q2 -o ./keys

# 2. Add public key to server trust store
curl -X POST https://certificator.local:8443/api/v1/keys \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d @keys/SITE01-KEY-2026-Q2.json

# 3. Update site configuration
curl -X PATCH https://certificator.local:8443/api/v1/config/SITE01 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"signing": {"key_id": "SITE01-KEY-2026-Q2"}}'

# 4. Deploy new private key to signing infrastructure
# (depends on storage option)

# 5. Mark old key as inactive for signing
curl -X PATCH https://certificator.local:8443/api/v1/keys/SITE01-KEY-2026-Q1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"signing_enabled": false}'
```

### Verification During Transition

During rotation, both old and new keys should verify:

```python
def verify_with_key_history(bundle_path: Path, trusted_keys: list[bytes]) -> bool:
    """Try verification with multiple keys (for rotation period)."""
    for key in trusted_keys:
        is_valid, _ = verify_bundle(bundle_path, {"any": key})
        if is_valid:
            return True
    return False
```

## Compromise Response

### Key Compromise Detected

If a private key is compromised:

```
IMMEDIATE ACTIONS (within 1 hour):
1. Revoke key on server
2. Generate new keypair
3. Notify all sites using that key
4. Audit recent certificates signed with compromised key

FOLLOW-UP (within 24 hours):
5. Deploy new keys
6. Re-test and re-sign affected certificates if needed
7. Document incident
8. Review how compromise occurred
```

### Revocation Command

```bash
# Revoke compromised key immediately
curl -X POST https://certificator.local:8443/api/v1/keys/SITE01-KEY-2026-Q1/revoke \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"reason": "Potential compromise - USB lost", "revoked_at": "2026-01-12T15:00:00Z"}'
```

### Certificate Re-validation

Certificates signed before revocation may still be valid if:
1. Signed before compromise window
2. Can prove timestamp authenticity

Certificates signed during/after compromise should be:
1. Flagged for review
2. Re-tested and re-signed with new key if needed

## Offline Verification

### CLI Verifier

```bash
# Verify bundle with embedded public key
cert-verify bundle.zip

# Verify with specific public key file
cert-verify --key SITE01-KEY-2026.pub bundle.zip

# Verify with multiple trusted keys
cert-verify --keyring /path/to/trusted-keys/ bundle.zip

# Output verification details
cert-verify -v bundle.zip
```

### Verification Without Network

The bundle contains everything needed for offline verification:
1. `publickey.pem` - The public key used for signing
2. `signature.json` - Signature metadata and the signature itself
3. `manifest.json` - The signed data

```python
# Offline verification flow
def verify_offline(bundle_path: Path) -> bool:
    with zipfile.ZipFile(bundle_path) as zf:
        # 1. Extract public key
        public_key = zf.read("publickey.pem")
        
        # 2. Extract signature
        sig_data = json.loads(zf.read("signature.json"))
        
        # 3. Verify all file hashes
        manifest = json.loads(zf.read("manifest.json"))
        for filename, expected_hash in manifest["files"].items():
            if filename == "signature.json":
                continue
            actual_hash = hashlib.sha256(zf.read(filename)).hexdigest()
            if actual_hash != expected_hash:
                return False
        
        # 4. Verify signature
        return verify_signature(sig_data, public_key)
```

### Trust Decisions

When verifying offline, the user must decide:

1. **Trust embedded key**: Accept any valid signature
   - Suitable for: Quick checks, low-security
   - Risk: Attacker could create fake bundle with their own key

2. **Trust specific keys**: Only accept known public keys
   - Suitable for: Production verification
   - Requires: Pre-distributed trusted key list

3. **Trust key server**: Fetch trusted keys from server
   - Suitable for: Online verification
   - Requires: Network access to key server

## Upload Token Management

### Generate Upload Token

```python
import secrets
import hashlib

def generate_upload_token() -> tuple[str, str]:
    """Generate an upload token. Returns (token, hash)."""
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    return token, token_hash
```

### Token Storage (Server)

```python
# Never store the raw token, only the hash
token, token_hash = generate_upload_token()

# Store in database
await db.execute(
    insert(upload_tokens).values(
        token_hash=token_hash,
        site_id="SITE01",
        description="Main floor testing station",
        expires_at=datetime.utcnow() + timedelta(days=90)
    )
)

# Display token to admin (one time only!)
print(f"Upload token for SITE01: {token}")
print("⚠️ Store this securely! It cannot be recovered.")
```

### Token Rotation

```bash
# Generate new token
NEW_TOKEN=$(curl -X POST https://certificator.local:8443/api/v1/tokens \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"site_id": "SITE01", "description": "Q2 2026 token"}' \
  | jq -r '.token')

# Update site configuration with new token
# Deploy to testing stations

# Revoke old token after transition period
curl -X DELETE https://certificator.local:8443/api/v1/tokens/$OLD_TOKEN_ID \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

## Security Checklist

### Key Generation
- [ ] Use cryptographically secure random number generator
- [ ] Generate keys on a secure, air-gapped machine if high-security
- [ ] Verify key generation tool integrity

### Key Storage
- [ ] Private keys encrypted at rest
- [ ] Private keys never in version control
- [ ] Private keys access logged
- [ ] Backup keys stored in separate physical location

### Key Distribution
- [ ] Public keys distributed via authenticated channel
- [ ] Public key fingerprints verified out-of-band
- [ ] Key distribution logged

### Key Usage
- [ ] Signing operations logged
- [ ] Keys rotated on schedule
- [ ] Unused keys revoked promptly

### Monitoring
- [ ] Alert on unexpected signing activity
- [ ] Alert on failed signature verifications
- [ ] Regular audit of key access logs

## Key File Formats

### Private Key (.key)
```
# Certificator Ed25519 Private Key
# Key ID: SITE01-KEY-2026
# Generated: 2026-01-01T00:00:00Z
# WARNING: Keep this file secure!

MC4CAQAwBQYDK2VwBCIEIKz3mJ7...base64...
```

### Public Key (.pub)
```
# Certificator Ed25519 Public Key
# Key ID: SITE01-KEY-2026
# Generated: 2026-01-01T00:00:00Z

MCowBQYDK2VwAyEAp4V...base64...
```

### PEM Format (publickey.pem in bundle)
```
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAp4V7Qm8...base64...
-----END PUBLIC KEY-----
```

