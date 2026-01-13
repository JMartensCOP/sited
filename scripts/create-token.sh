#!/bin/bash
# Generate upload token for Certificator server

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

read -p "Enter site ID (e.g., SITE01): " SITE_ID
if [ -z "$SITE_ID" ]; then
    echo "Site ID is required"
    exit 1
fi

read -p "Enter description (optional): " DESCRIPTION
DESCRIPTION=${DESCRIPTION:-"Upload token for $SITE_ID"}

echo "Generating upload token..."

python3 <<EOF
import secrets
import hashlib
import sqlite3
from datetime import datetime, timedelta

site_id = "$SITE_ID"
description = "$DESCRIPTION"
db_path = "/var/lib/certificator/db/certificator.db"

# Generate token
token = secrets.token_urlsafe(32)
token_hash = hashlib.sha256(token.encode()).hexdigest()

# Store in database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
    INSERT INTO upload_tokens (token_hash, site_id, description, created_at, is_active)
    VALUES (?, ?, ?, ?, ?)
""", (token_hash, site_id, description, datetime.utcnow().isoformat(), 1))

conn.commit()
conn.close()

print(f"✓ Upload token generated for {site_id}")
print(f"\nToken: {token}")
print(f"\n⚠️  Store this token securely! It cannot be recovered.")
print(f"\nAdd to site config or kernel cmdline:")
print(f"  cert_token={token}")
EOF

