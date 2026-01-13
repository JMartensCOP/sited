# Certificator Quick Start Guide

## Prerequisites

- Fresh Arch Linux installation (server) OR Docker installed
- Root access (for native install) OR Docker access (for containerized)
- Network connectivity

## Deployment Options

### Option 1: Docker Deployment (Recommended)

See [Docker Deployment Guide](docker/README.md) for containerized setup.

Quick start:
```bash
# Copy environment template
cp env.template .env
# Edit .env with your network settings

# Deploy
./scripts/docker-deploy.sh
```

### Option 2: Native Installation

## Native Installation Steps

### 1. Install Server

```bash
# Clone repository (or extract if you have it)
cd /opt
git clone <your-repo-url> certificator
cd certificator

# Run installation script
sudo ./scripts/install-server.sh
```

This will:
- Install required packages (Python, nginx, dnsmasq, etc.)
- Create certificator user and directories
- Set up database
- Install Python dependencies

### 2. Configure PXE Server

```bash
# Configure dnsmasq and nginx for PXE boot
sudo ./scripts/setup-pxe.sh
```

This will:
- Detect your network interface
- Configure DHCP/TFTP
- Download iPXE binaries
- Set up HTTP boot server

### 3. Generate Signing Keys

```bash
# Generate Ed25519 keypair
./scripts/generate-keys.sh
# Enter key ID: SITE01-KEY-2026
```

This creates:
- `keys/SITE01-KEY-2026.key` (private - keep secure!)
- `keys/SITE01-KEY-2026.pub` (public)

### 4. Create Upload Token

```bash
# Generate upload token
./scripts/create-token.sh
# Enter site ID: SITE01
```

### 5. Build ISO/Netboot

```bash
# Build the live ISO
./scripts/build-iso.sh
```

This creates:
- `out/certificator-*.iso` (for USB boot)
- `out/netboot/` (for PXE boot)

### 6. Deploy Netboot Artifacts

```bash
# Copy to PXE server
sudo ./scripts/deploy-netboot.sh
```

### 7. Start Services

```bash
# Start all services
sudo systemctl start certificator-server
sudo systemctl start dnsmasq
sudo systemctl start nginx

# Enable on boot
sudo systemctl enable certificator-server dnsmasq nginx
```

### 8. Test PXE Boot

1. Boot a target machine
2. Enable PXE/Network boot in BIOS/UEFI
3. Select "Quick Test" from iPXE menu
4. Wait for tests to complete
5. Certificate bundle will be generated and uploaded

## Manual Testing (Without PXE)

If you want to test the application directly:

```bash
# Install app dependencies
cd app
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"

# Run inventory collection
certificator --inventory

# Run tests
certificator --run-tests --profile quick

# Verify a bundle
cert-verify /path/to/bundle.zip
```

## Configuration

### Server Configuration

Edit `/etc/certificator/config.json` (create if needed):

```json
{
  "site_id": "SITE01",
  "server": {
    "api_url": "https://your-server:8443",
    "upload_url": "https://your-server:8443/api/v1/upload",
    "upload_token": "your-token-here"
  },
  "signing": {
    "key_id": "SITE01-KEY-2026",
    "private_key": "base64-encoded-key",
    "public_key": "base64-encoded-key"
  }
}
```

### PXE Configuration

Edit `/etc/dnsmasq.d/certificator.conf`:
- Adjust DHCP range
- Set gateway/router IP
- Set DNS servers

## Troubleshooting

### PXE Boot Not Working

```bash
# Check dnsmasq
sudo systemctl status dnsmasq
sudo journalctl -u dnsmasq -f

# Check nginx
sudo systemctl status nginx
sudo nginx -t

# Check firewall
sudo iptables -L -n
# Allow ports 67, 69, 80
```

### Server Not Starting

```bash
# Check logs
sudo journalctl -u certificator-server -f

# Check database
ls -la /var/lib/certificator/db/

# Test manually
cd server
source venv/bin/activate
python -m certificator_server.main
```

### Tests Failing

```bash
# Check if tools are installed
which stress-ng memtester smartctl

# Install missing tools
sudo pacman -S stress-ng memtester smartmontools
```

## Next Steps

1. Customize test profiles in `app/certificator/core/runner.py`
2. Add custom tests in `app/certificator/tests/`
3. Customize PDF template in `app/certificator/certificate/pdf.py`
4. Set up HTTPS/TLS for server
5. Configure backup for certificate bundles

## Docker Deployment

For containerized deployment, see [Docker Deployment Guide](docker/README.md).

Quick Docker start:
```bash
cp .env.example .env
# Edit .env with your settings
./scripts/docker-deploy.sh
```

## Support

See full documentation in `docs/` directory.

