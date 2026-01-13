#!/bin/bash
# Certificator ISO Build Script
# Builds Arch Linux live ISO with Certificator application

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Certificator ISO Build                                ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
ISO_DIR="$PROJECT_ROOT/iso"
OUT_DIR="$PROJECT_ROOT/out"

# Check if archiso is installed
if ! command -v mkarchiso &> /dev/null; then
    echo -e "${YELLOW}archiso not found. Installing...${NC}"
    if [[ $EUID -ne 0 ]]; then
        echo -e "${RED}Need root to install archiso. Run: sudo pacman -S archiso${NC}"
        exit 1
    fi
    pacman -S --noconfirm archiso
fi

# Create output directory
mkdir -p "$OUT_DIR"

# Install Python app into ISO profile
echo -e "${GREEN}[1/6] Installing Python application into ISO profile...${NC}"
APP_INSTALL_DIR="$ISO_DIR/archiso-profile/airootfs/usr/local/lib/certificator"
mkdir -p "$APP_INSTALL_DIR"

# Copy app files
cp -r "$PROJECT_ROOT/app/certificator" "$APP_INSTALL_DIR/"
cp "$PROJECT_ROOT/app/pyproject.toml" "$APP_INSTALL_DIR/../"

# Create wrapper scripts
cat > "$ISO_DIR/archiso-profile/airootfs/usr/local/bin/certificator" <<'EOF'
#!/bin/bash
# Certificator wrapper script
export PYTHONPATH="/usr/local/lib/certificator:$PYTHONPATH"
python3 -m certificator.cli.main "$@"
EOF

cat > "$ISO_DIR/archiso-profile/airootfs/usr/local/bin/cert-verify" <<'EOF'
#!/bin/bash
# Certificate verification wrapper
export PYTHONPATH="/usr/local/lib/certificator:$PYTHONPATH"
python3 -m certificator.cli.verify "$@"
EOF

chmod +x "$ISO_DIR/archiso-profile/airootfs/usr/local/bin/certificator"
chmod +x "$ISO_DIR/archiso-profile/airootfs/usr/local/bin/cert-verify"

# Install Python packages in ISO
echo -e "${GREEN}[2/6] Installing Python dependencies...${NC}"
# This will be done during ISO build via packages.x86_64
# But we need to ensure pip packages are available
cat >> "$ISO_DIR/archiso-profile/airootfs/root/.automated_script.sh" <<'EOF'
#!/bin/bash
# Post-install script for ISO

# Install Python packages
pip install --break-system-packages \
    textual \
    pydantic \
    pynacl \
    aiohttp \
    aiofiles \
    reportlab \
    qrcode \
    pillow \
    py-cpuinfo \
    psutil \
    python-dateutil \
    structlog \
    jsonschema

# Create working directory
mkdir -p /run/certificator
chmod 777 /run/certificator

# Enable certificator service
systemctl enable certificator.service
EOF

chmod +x "$ISO_DIR/archiso-profile/airootfs/root/.automated_script.sh"

# Build ISO
echo -e "${GREEN}[3/6] Building ISO (this will take 10-20 minutes)...${NC}"
cd "$ISO_DIR"

# Clean previous build
rm -rf work out

# Build
mkarchiso -v -w work -o "$OUT_DIR" archiso-profile/

# Check if build succeeded
if [ -f "$OUT_DIR"/*.iso ]; then
    ISO_FILE=$(ls "$OUT_DIR"/*.iso | head -n1)
    ISO_SIZE=$(du -h "$ISO_FILE" | cut -f1)
    echo -e "${GREEN}✓ ISO built successfully: $ISO_FILE ($ISO_SIZE)${NC}"
else
    echo -e "${RED}✗ ISO build failed!${NC}"
    exit 1
fi

# Extract netboot artifacts
echo -e "${GREEN}[4/6] Extracting netboot artifacts...${NC}"
NETBOOT_DIR="$OUT_DIR/netboot"
mkdir -p "$NETBOOT_DIR/arch/boot/x86_64"

# Mount ISO temporarily to extract files
TMP_MOUNT=$(mktemp -d)
mount -o loop "$ISO_FILE" "$TMP_MOUNT" || {
    echo -e "${YELLOW}Could not mount ISO. Using 7z or isoinfo to extract...${NC}"
    # Try 7z
    if command -v 7z &> /dev/null; then
        7z x "$ISO_FILE" -o"$TMP_MOUNT" arch/boot/x86_64/vmlinuz-linux arch/boot/x86_64/initramfs-linux.img arch/x86_64/airootfs.sfs 2>/dev/null || true
    fi
}

# Copy boot files
if [ -d "$TMP_MOUNT/arch/boot/x86_64" ]; then
    cp "$TMP_MOUNT/arch/boot/x86_64/vmlinuz-linux" "$NETBOOT_DIR/arch/boot/x86_64/" 2>/dev/null || true
    cp "$TMP_MOUNT/arch/boot/x86_64/initramfs-linux.img" "$NETBOOT_DIR/arch/boot/x86_64/" 2>/dev/null || true
    cp "$TMP_MOUNT/arch/x86_64/airootfs.sfs" "$NETBOOT_DIR/arch/x86_64/" 2>/dev/null || true
fi

# Unmount
umount "$TMP_MOUNT" 2>/dev/null || true
rmdir "$TMP_MOUNT" 2>/dev/null || true

# Create checksums
echo -e "${GREEN}[5/6] Creating checksums...${NC}"
cd "$NETBOOT_DIR"
find . -type f -exec sha256sum {} \; > SHA256SUMS 2>/dev/null || true

# Create deployment package
echo -e "${GREEN}[6/6] Creating deployment package...${NC}"
cd "$OUT_DIR"
tar -czf certificator-netboot.tar.gz -C netboot . 2>/dev/null || true

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Build Complete!                                        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Output files:${NC}"
echo "  ISO: $ISO_FILE"
echo "  Netboot: $NETBOOT_DIR/"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Test ISO: Write to USB and boot"
echo "  2. Deploy netboot: ./scripts/deploy-netboot.sh"
echo ""

