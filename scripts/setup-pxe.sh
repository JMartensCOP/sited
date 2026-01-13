#!/bin/bash
# Certificator PXE Server Setup Script
# Configures dnsmasq and nginx for PXE boot

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Certificator PXE Server Setup                          ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}"
   exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Detect network interface
echo -e "${YELLOW}Detecting network interface...${NC}"
INTERFACE=$(ip route | grep default | awk '{print $5}' | head -n1)
if [ -z "$INTERFACE" ]; then
    echo -e "${RED}Could not detect network interface. Please specify manually.${NC}"
    read -p "Enter network interface (e.g., eth0, enp0s3): " INTERFACE
fi

# Get IP address
IP_ADDR=$(ip -4 addr show "$INTERFACE" | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | head -n1)
if [ -z "$IP_ADDR" ]; then
    echo -e "${RED}Could not detect IP address for $INTERFACE${NC}"
    read -p "Enter server IP address: " IP_ADDR
fi

# Get network info
read -p "Enter DHCP range start (default: 192.168.1.100): " DHCP_START
DHCP_START=${DHCP_START:-192.168.1.100}

read -p "Enter DHCP range end (default: 192.168.1.200): " DHCP_END
DHCP_END=${DHCP_END:-192.168.1.200}

read -p "Enter network mask (default: 255.255.255.0): " NETMASK
NETMASK=${NETMASK:-255.255.255.0}

read -p "Enter gateway/router IP (default: 192.168.1.1): " GATEWAY
GATEWAY=${GATEWAY:-192.168.1.1}

echo ""
echo -e "${YELLOW}Configuration:${NC}"
echo "  Interface: $INTERFACE"
echo "  Server IP: $IP_ADDR"
echo "  DHCP Range: $DHCP_START - $DHCP_END"
echo "  Gateway: $GATEWAY"
echo ""
read -p "Continue? (y/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

# Update dnsmasq config
echo -e "${GREEN}[1/5] Configuring dnsmasq...${NC}"
sed -i "s/interface=eth0/interface=$INTERFACE/g" /etc/dnsmasq.d/certificator.conf
sed -i "s/dhcp-range=.*/dhcp-range=$INTERFACE,$DHCP_START,$DHCP_END,$NETMASK,1h/g" /etc/dnsmasq.d/certificator.conf
sed -i "s/dhcp-option=option:router,.*/dhcp-option=option:router,$GATEWAY/g" /etc/dnsmasq.d/certificator.conf
sed -i "s/dhcp-option=66,.*/dhcp-option=66,$IP_ADDR/g" /etc/dnsmasq.d/certificator.conf
sed -i "s|tftp-root=.*|tftp-root=/srv/certificator/tftp|g" /etc/dnsmasq.d/certificator.conf
sed -i "s|http://.*/boot|http://$IP_ADDR/boot|g" /etc/dnsmasq.d/certificator.conf

# Download iPXE binaries
echo -e "${GREEN}[2/5] Downloading iPXE binaries...${NC}"
mkdir -p /srv/certificator/tftp

if [ ! -f /srv/certificator/tftp/undionly.kpxe ]; then
    echo "Downloading undionly.kpxe (BIOS)..."
    wget -q -O /srv/certificator/tftp/undionly.kpxe \
        http://boot.ipxe.org/undionly.kpxe || {
        echo -e "${YELLOW}Download failed, trying alternative...${NC}"
        curl -L -o /srv/certificator/tftp/undionly.kpxe \
            https://github.com/ipxe/ipxe/releases/download/v1.21.1/undionly.kpxe || true
    }
fi

if [ ! -f /srv/certificator/tftp/snponly.efi ]; then
    echo "Downloading snponly.efi (UEFI)..."
    wget -q -O /srv/certificator/tftp/snponly.efi \
        http://boot.ipxe.org/snponly.efi || {
        echo -e "${YELLOW}Download failed, trying alternative...${NC}"
        curl -L -o /srv/certificator/tftp/snponly.efi \
            https://github.com/ipxe/ipxe/releases/download/v1.21.1/snponly.efi || true
    }
fi

chmod 644 /srv/certificator/tftp/*.kpxe /srv/certificator/tftp/*.efi 2>/dev/null || true

# Copy iPXE menu
echo -e "${GREEN}[3/5] Installing iPXE menu...${NC}"
mkdir -p /srv/certificator/http/boot
cp "$PROJECT_ROOT/pxe/ipxe/menu.ipxe" /srv/certificator/http/boot/menu.ipxe

# Update menu with server IP
sed -i "s|set server-ip \${next-server}|set server-ip $IP_ADDR|g" /srv/certificator/http/boot/menu.ipxe
sed -i "s|set boot-url http://\${server-ip}/boot|set boot-url http://$IP_ADDR/boot|g" /srv/certificator/http/boot/menu.ipxe
sed -i "s|set api-url https://\${server-ip}:8443|set api-url https://$IP_ADDR:8443|g" /srv/certificator/http/boot/menu.ipxe

# Configure nginx
echo -e "${GREEN}[4/5] Configuring nginx...${NC}"
if [ ! -f /etc/nginx/conf.d/certificator-boot.conf ]; then
    cat > /etc/nginx/conf.d/certificator-boot.conf <<EOF
server {
    listen 80;
    server_name $IP_ADDR;
    
    location /boot/ {
        alias /srv/certificator/http/boot/;
        autoindex on;
        sendfile on;
        tcp_nopush on;
        tcp_nodelay on;
        add_header Accept-Ranges bytes;
        
        types {
            application/octet-stream sfs kpxe efi;
            text/plain ipxe;
        }
        
        expires 1h;
        add_header Cache-Control "public, must-revalidate";
    }
    
    location /config/ {
        alias /srv/certificator/http/config/;
        autoindex off;
        types {
            application/json json;
        }
    }
    
    location /health {
        return 200 "OK\n";
        add_header Content-Type text/plain;
    }
}
EOF
fi

# Test nginx config
nginx -t || {
    echo -e "${RED}Nginx configuration test failed!${NC}"
    exit 1
}

# Set permissions
chown -R certificator:certificator /srv/certificator
chmod -R 755 /srv/certificator

# Enable and start services
echo -e "${GREEN}[5/5] Starting services...${NC}"
systemctl enable dnsmasq nginx
systemctl restart dnsmasq nginx

# Check services
if systemctl is-active --quiet dnsmasq; then
    echo -e "${GREEN}✓ dnsmasq is running${NC}"
else
    echo -e "${RED}✗ dnsmasq failed to start${NC}"
fi

if systemctl is-active --quiet nginx; then
    echo -e "${GREEN}✓ nginx is running${NC}"
else
    echo -e "${RED}✗ nginx failed to start${NC}"
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     PXE Server Setup Complete!                            ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Build ISO: ./scripts/build-iso.sh"
echo "  2. Deploy netboot: ./scripts/deploy-netboot.sh"
echo "  3. Test PXE boot on a target machine"
echo ""
echo -e "${YELLOW}PXE Server:${NC}"
echo "  DHCP: $IP_ADDR:67"
echo "  TFTP: $IP_ADDR:69"
echo "  HTTP: http://$IP_ADDR/boot/"
echo ""

