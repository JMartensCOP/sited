#!/bin/bash
# Generate Docker configuration files from .env
# This script reads .env and generates dnsmasq and iPXE configs with correct IPs

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}Generating Docker configuration files...${NC}"

# Load .env file if it exists
if [ -f "$PROJECT_ROOT/.env" ]; then
    set -a
    source "$PROJECT_ROOT/.env"
    set +a
else
    echo -e "${YELLOW}Warning: .env file not found, using defaults${NC}"
fi

# Set defaults
PXE_INTERFACE=${PXE_INTERFACE:-eth0}
PXE_CONTAINER_IP=${PXE_CONTAINER_IP:-192.168.1.10}
PXE_DHCP_START=${PXE_DHCP_START:-192.168.1.100}
PXE_DHCP_END=${PXE_DHCP_END:-192.168.1.200}
PXE_GATEWAY=${PXE_GATEWAY:-192.168.1.1}
PXE_NETMASK=${PXE_NETMASK:-255.255.255.0}
CERT_SERVER_PORT=${CERT_SERVER_PORT:-8443}

# Validate network interface exists (Linux only)
if [ -d "/sys/class/net" ]; then
    if [ ! -d "/sys/class/net/$PXE_INTERFACE" ]; then
        echo -e "${RED}Error: Network interface '$PXE_INTERFACE' not found${NC}"
        echo "Available interfaces:"
        ls /sys/class/net/ | grep -v lo
        exit 1
    fi
    echo -e "${GREEN}✓ Network interface '$PXE_INTERFACE' found${NC}"
fi

# Generate dnsmasq configuration
echo -e "${GREEN}Generating dnsmasq configuration...${NC}"
DNSMASQ_CONF="$PROJECT_ROOT/pxe/dnsmasq/certificator.conf"

# Create backup if exists
if [ -f "$DNSMASQ_CONF" ]; then
    cp "$DNSMASQ_CONF" "$DNSMASQ_CONF.bak"
fi

# Generate new config
cat > "$DNSMASQ_CONF" <<EOF
# =============================================================================
# CERTIFICATOR PXE SERVER - dnsmasq configuration (Auto-generated)
# =============================================================================
# Generated: $(date)
# Interface: $PXE_INTERFACE
# Container IP: $PXE_CONTAINER_IP

# -----------------------------------------------------------------------------
# GENERAL
# -----------------------------------------------------------------------------
interface=$PXE_INTERFACE
bind-interfaces

# Don't function as a DNS server
port=0

# Logging
log-queries
log-dhcp
log-facility=/var/log/certificator-pxe.log

# -----------------------------------------------------------------------------
# DHCP CONFIGURATION
# -----------------------------------------------------------------------------
# DHCP range
dhcp-range=$PXE_INTERFACE,$PXE_DHCP_START,$PXE_DHCP_END,$PXE_NETMASK,1h

# Gateway
dhcp-option=option:router,$PXE_GATEWAY

# DNS servers
dhcp-option=option:dns-server,$PXE_GATEWAY,8.8.8.8

# -----------------------------------------------------------------------------
# PXE BOOT CONFIGURATION
# -----------------------------------------------------------------------------
# Enable TFTP server
enable-tftp
tftp-root=/srv/certificator/tftp

# Tag requests by architecture
dhcp-match=set:bios,option:client-arch,0
dhcp-match=set:efi32,option:client-arch,6
dhcp-match=set:efi64,option:client-arch,7
dhcp-match=set:efi64,option:client-arch,9

# Boot file for BIOS clients
dhcp-boot=tag:bios,undionly.kpxe

# Boot file for UEFI x64 clients
dhcp-boot=tag:efi64,snponly.efi

# Boot file for UEFI x86 clients (rare)
dhcp-boot=tag:efi32,snponly.efi

# Detect iPXE clients (already chainloaded) and serve HTTP menu
dhcp-userclass=set:ipxe,iPXE
dhcp-boot=tag:ipxe,http://$PXE_CONTAINER_IP/boot/menu.ipxe

# Set the TFTP/next-server IP
dhcp-option=66,$PXE_CONTAINER_IP

# -----------------------------------------------------------------------------
# PXE SERVICE
# -----------------------------------------------------------------------------
pxe-prompt="Press F8 for Certificator boot menu", 3
pxe-service=x86PC,"Certificator (BIOS)",undionly.kpxe
pxe-service=x86-64_EFI,"Certificator (UEFI)",snponly.efi
EOF

echo -e "${GREEN}✓ dnsmasq config generated: $DNSMASQ_CONF${NC}"

# Update iPXE menu with server IP
echo -e "${GREEN}Updating iPXE menu...${NC}"
MENU_FILE="$PROJECT_ROOT/pxe/ipxe/menu.ipxe"

# Create backup if exists
if [ -f "$MENU_FILE" ]; then
    cp "$MENU_FILE" "$MENU_FILE.bak"
fi

# Update server IP in menu
# Replace ${next-server} with actual IP for Docker deployment
sed -i "s|set server-ip \${next-server}|set server-ip $PXE_CONTAINER_IP|g" "$MENU_FILE"
sed -i "s|set boot-url http://\${server-ip}/boot|set boot-url http://$PXE_CONTAINER_IP/boot|g" "$MENU_FILE"
sed -i "s|set api-url https://\${server-ip}:8443|set api-url https://$PXE_CONTAINER_IP:$CERT_SERVER_PORT|g" "$MENU_FILE"

# Also update any hardcoded IPs if they exist
sed -i "s|http://192\.168\.1\.10|http://$PXE_CONTAINER_IP|g" "$MENU_FILE"
sed -i "s|https://192\.168\.1\.10|https://$PXE_CONTAINER_IP|g" "$MENU_FILE"

echo -e "${GREEN}✓ iPXE menu updated${NC}"

# Generate Macvlan network config summary
echo ""
echo -e "${GREEN}Configuration Summary:${NC}"
echo "  Interface: $PXE_INTERFACE"
echo "  Container IP: $PXE_CONTAINER_IP"
echo "  DHCP Range: $PXE_DHCP_START - $PXE_DHCP_END"
echo "  Gateway: $PXE_GATEWAY"
echo "  Server Port: $CERT_SERVER_PORT"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Review generated configs: $DNSMASQ_CONF"
echo "  2. Start containers: docker-compose up -d"
echo ""

