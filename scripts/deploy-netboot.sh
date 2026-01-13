#!/bin/bash
# Deploy netboot artifacts to PXE server

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUT_DIR="$PROJECT_ROOT/out/netboot"

if [ ! -d "$OUT_DIR" ]; then
    echo -e "${RED}Netboot directory not found. Run ./scripts/build-iso.sh first.${NC}"
    exit 1
fi

if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}"
   exit 1
fi

echo -e "${GREEN}Deploying netboot artifacts to PXE server...${NC}"

# Copy files
cp -r "$OUT_DIR"/* /srv/certificator/http/boot/ 2>/dev/null || {
    echo -e "${YELLOW}Some files may not exist yet. Continuing...${NC}"
}

# Copy iPXE menu
cp "$PROJECT_ROOT/pxe/ipxe/menu.ipxe" /srv/certificator/http/boot/menu.ipxe

# Set permissions
chown -R certificator:certificator /srv/certificator/http/boot
chmod -R 755 /srv/certificator/http/boot

echo -e "${GREEN}✓ Netboot artifacts deployed${NC}"
echo ""
echo "Files available at: http://$(hostname -I | awk '{print $1}')/boot/"

