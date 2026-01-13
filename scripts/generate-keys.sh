#!/bin/bash
# Generate Ed25519 signing keypair for Certificator

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
KEYS_DIR="$PROJECT_ROOT/keys"

mkdir -p "$KEYS_DIR"

read -p "Enter key ID (e.g., SITE01-KEY-2026): " KEY_ID
if [ -z "$KEY_ID" ]; then
    echo "Key ID is required"
    exit 1
fi

echo "Generating Ed25519 keypair..."

python3 <<EOF
import base64
from datetime import datetime
from pathlib import Path
from nacl.signing import SigningKey

key_id = "$KEY_ID"
keys_dir = Path("$KEYS_DIR")

# Generate keys
signing_key = SigningKey.generate()
verify_key = signing_key.verify_key

private_key_b64 = base64.b64encode(bytes(signing_key)).decode('ascii')
public_key_b64 = base64.b64encode(bytes(verify_key)).decode('ascii')

# Write private key
private_key_path = keys_dir / f"{key_id}.key"
private_key_path.write_text(f"""# Certificator Ed25519 Private Key
# Key ID: {key_id}
# Generated: {datetime.utcnow().isoformat()}Z
# WARNING: Keep this file secure! Do not commit to version control.

{private_key_b64}
""")
private_key_path.chmod(0o600)

# Write public key
public_key_path = keys_dir / f"{key_id}.pub"
public_key_path.write_text(f"""# Certificator Ed25519 Public Key
# Key ID: {key_id}
# Generated: {datetime.utcnow().isoformat()}Z

{public_key_b64}
""")

print(f"✓ Keypair generated:")
print(f"  Private: {private_key_path}")
print(f"  Public:  {public_key_path}")
print(f"\nPublic key (base64): {public_key_b64}")
EOF

echo ""
echo -e "\033[1;33m⚠️  Keep the private key (.key file) secure!${NC}"
echo -e "\033[1;33m⚠️  Never commit private keys to version control!${NC}"

