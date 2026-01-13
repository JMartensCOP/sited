#!/bin/bash
# Certificator Server Installation Script
# Run on a fresh Arch Linux server installation

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Certificator Server Installation                      ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}"
   exit 1
fi

# Detect project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo -e "${YELLOW}Project root: $PROJECT_ROOT${NC}"
echo ""

# Update system
echo -e "${GREEN}[1/8] Updating system packages...${NC}"
pacman -Syu --noconfirm

# Install required packages
echo -e "${GREEN}[2/8] Installing required packages...${NC}"
pacman -S --noconfirm \
    base-devel \
    git \
    python \
    python-pip \
    python-virtualenv \
    nginx \
    dnsmasq \
    postgresql \
    sqlite \
    openssl \
    curl \
    wget \
    jq \
    unzip \
    zip

# Create certificator user
echo -e "${GREEN}[3/8] Creating certificator user...${NC}"
if ! id -u certificator &>/dev/null; then
    useradd -r -s /bin/bash -d /var/lib/certificator -m certificator
    echo -e "${GREEN}User 'certificator' created${NC}"
else
    echo -e "${YELLOW}User 'certificator' already exists${NC}"
fi

# Create directories
echo -e "${GREEN}[4/8] Creating directories...${NC}"
mkdir -p /var/lib/certificator/{bundles,config/sites,config/profiles,keys,db}
mkdir -p /srv/certificator/{tftp,http/boot,http/config}
mkdir -p /etc/certificator
mkdir -p /var/log/certificator

# Set permissions
chown -R certificator:certificator /var/lib/certificator
chown -R certificator:certificator /srv/certificator
chmod 755 /var/lib/certificator
chmod 755 /srv/certificator

# Install Python dependencies
echo -e "${GREEN}[5/8] Installing Python application...${NC}"
cd "$PROJECT_ROOT/app"

# Create virtual environment
if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"

# Install server dependencies
cd "$PROJECT_ROOT/server"
if [ ! -d "venv" ]; then
    python -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo -e "${GREEN}[6/8] Initializing database...${NC}"
cd "$PROJECT_ROOT/server"
source venv/bin/activate

# Create SQLite database (for MVP)
sqlite3 /var/lib/certificator/db/certificator.db <<EOF
CREATE TABLE IF NOT EXISTS certificates (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL UNIQUE,
    site_id TEXT,
    serial_number TEXT,
    system_uuid TEXT,
    profile_id TEXT,
    overall_status TEXT NOT NULL,
    manufacturer TEXT,
    product_name TEXT,
    tests_total INTEGER,
    tests_passed INTEGER,
    generated_at TEXT NOT NULL,
    uploaded_at TEXT DEFAULT (datetime('now')),
    storage_path TEXT NOT NULL,
    manifest TEXT,
    inventory TEXT
);

CREATE INDEX IF NOT EXISTS idx_serial ON certificates(serial_number);
CREATE INDEX IF NOT EXISTS idx_site ON certificates(site_id);
CREATE INDEX IF NOT EXISTS idx_status ON certificates(overall_status);
CREATE INDEX IF NOT EXISTS idx_generated ON certificates(generated_at);

CREATE TABLE IF NOT EXISTS upload_tokens (
    token_hash TEXT PRIMARY KEY,
    site_id TEXT,
    description TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    is_active INTEGER DEFAULT 1
);
EOF

chown certificator:certificator /var/lib/certificator/db/certificator.db

# Copy configuration files
echo -e "${GREEN}[7/8] Installing configuration files...${NC}"

# Copy dnsmasq config
cp "$PROJECT_ROOT/pxe/dnsmasq/certificator.conf" /etc/dnsmasq.d/certificator.conf

# Copy nginx config
cp "$PROJECT_ROOT/pxe/nginx/certificator-boot.conf" /etc/nginx/conf.d/certificator-boot.conf 2>/dev/null || true

# Create systemd service
cat > /etc/systemd/system/certificator-server.service <<EOF
[Unit]
Description=Certificator Server
After=network.target postgresql.service

[Service]
Type=simple
User=certificator
Group=certificator
WorkingDirectory=$PROJECT_ROOT/server
Environment="PATH=$PROJECT_ROOT/server/venv/bin:/usr/bin"
ExecStart=$PROJECT_ROOT/server/venv/bin/uvicorn certificator_server.main:app --host 0.0.0.0 --port 8443
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable services
echo -e "${GREEN}[8/8] Enabling services...${NC}"
systemctl daemon-reload
systemctl enable certificator-server.service
# Don't start yet - need to configure first

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Installation Complete!                                 ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Edit /etc/dnsmasq.d/certificator.conf (set IP addresses)"
echo "  2. Run: ./scripts/setup-pxe.sh"
echo "  3. Run: ./scripts/generate-keys.sh"
echo "  4. Run: ./scripts/create-token.sh"
echo "  5. Start services: systemctl start certificator-server dnsmasq nginx"
echo ""

