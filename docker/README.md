# Certificator Docker Deployment Guide

## Overview

This guide covers deploying Certificator using Docker containers. The containerized deployment allows Certificator to run on any device with Docker, making it portable across different operating systems and platforms.

## Architecture

The Docker deployment consists of two main containers:

1. **certificator-server**: FastAPI application for certificate management
2. **pxe-server**: Combined dnsmasq (DHCP/TFTP) + nginx (HTTP boot) server

## Prerequisites

- Docker Engine 20.10+ or Docker Desktop
- docker-compose v2.0+ (or `docker compose` plugin)
- Network interface for PXE server (physical or bridged)
- Root/administrator access (for network configuration)

## Quick Start

### 1. Configure Environment

```bash
# Copy environment template
cp env.template .env
# or if .env.example exists: cp .env.example .env

# Edit .env with your network settings
nano .env
```

Key variables to set:
- `PXE_INTERFACE`: Your network interface (e.g., `eth0`, `enp0s3`)
- `PXE_CONTAINER_IP`: IP address for PXE container
- `PXE_DHCP_START` / `PXE_DHCP_END`: DHCP range
- `PXE_GATEWAY`: Network gateway

### 2. Deploy

```bash
# Run deployment script
./scripts/docker-deploy.sh
```

The script will:
- Validate Docker installation
- Generate configuration files
- Build Docker images
- Create network (Macvlan or Bridge)
- Start containers
- Deploy boot artifacts

### 3. Verify

```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs -f

# Test API server
curl http://localhost:8443/health
```

## Network Modes

### Macvlan Network (Recommended)

**Best for**: Bridged network adapters, production deployments

**Advantages**:
- Container appears as separate device on network
- No privileged mode needed
- Proper network isolation
- Works with bridged adapters

**Usage**:
```bash
docker-compose -f docker-compose.yml -f docker-compose.macvlan.yml up -d
```

**Requirements**:
- Linux host (Macvlan not supported on Windows/macOS Docker Desktop)
- Physical network interface
- Interface must support promiscuous mode

**Setup**:
```bash
# Enable promiscuous mode (may be required)
sudo ip link set eth0 promisc on
```

### Bridge Network + Privileged (Fallback)

**Best for**: Development, Windows/macOS, quick testing

**Advantages**:
- Works on any Docker host
- Simpler configuration
- No special network setup

**Disadvantages**:
- Requires privileged mode
- Less network isolation

**Usage**:
```bash
docker-compose -f docker-compose.yml -f docker-compose.bridge.yml up -d
```

## Configuration

### Environment Variables

Edit `.env` file:

```bash
# Network Configuration
PXE_INTERFACE=eth0
PXE_CONTAINER_IP=192.168.1.10
PXE_SUBNET=192.168.1.0/24
PXE_GATEWAY=192.168.1.1
PXE_DHCP_START=192.168.1.100
PXE_DHCP_END=192.168.1.200

# Server Configuration
CERT_SERVER_PORT=8443
CERT_SITE_ID=SITE01
```

### Regenerating Configuration

After changing `.env`, regenerate configs:

```bash
./scripts/docker-config-generator.sh
docker-compose restart pxe-server
```

## Volume Management

### Persistent Volumes

Data is stored in Docker volumes:

- `certificator-data`: Bundles, database, configs
- `pxe-boot`: Boot artifacts (kernel, initramfs, squashfs)
- `pxe-tftp`: iPXE binaries

### Backup

```bash
# Backup volumes
docker run --rm -v certificator-data:/data -v $(pwd):/backup \
    alpine tar czf /backup/certificator-data-backup.tar.gz -C /data .

# Restore
docker run --rm -v certificator-data:/data -v $(pwd):/backup \
    alpine tar xzf /backup/certificator-data-backup.tar.gz -C /data
```

### Mounting Local Directories

To use local directories instead of volumes:

```yaml
# In docker-compose.yml
volumes:
  - ./data/certificator:/var/lib/certificator
  - ./data/pxe-boot:/srv/certificator/http/boot
```

## Deploying Boot Artifacts

After building the ISO:

```bash
# Build ISO
./scripts/build-iso.sh

# Deploy to container
docker cp out/netboot/. certificator-pxe:/srv/certificator/http/boot/
```

Or mount directly:

```yaml
# In docker-compose.yml
volumes:
  - ./out/netboot:/srv/certificator/http/boot:ro
```

## Management Commands

### Start Services

```bash
docker-compose up -d
```

### Stop Services

```bash
# Graceful shutdown
./scripts/docker-stop.sh

# Or manually
docker-compose down
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f certificator-server
docker-compose logs -f pxe-server
```

### Restart Services

```bash
docker-compose restart
```

### Update Containers

```bash
# Rebuild and restart
docker-compose up -d --build
```

### Remove Everything

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs

# Check Docker daemon
docker info

# Verify network interface exists
ip link show
```

### DHCP Not Working

**Macvlan Mode**:
```bash
# Enable promiscuous mode
sudo ip link set eth0 promisc on

# Verify Macvlan network
docker network inspect certificator_pxe-macvlan

# Check container IP
docker inspect certificator-pxe | grep IPAddress
```

**Bridge Mode**:
```bash
# Verify privileged mode
docker inspect certificator-pxe | grep Privileged

# Check dnsmasq logs
docker-compose logs pxe-server | grep dnsmasq
```

### Network Interface Not Found

```bash
# List available interfaces
ip link show
# or
ifconfig

# Update .env with correct interface name
# Then regenerate configs
./scripts/docker-config-generator.sh
```

### Port Already in Use

```bash
# Check what's using the port
sudo lsof -i :8443
sudo lsof -i :80
sudo lsof -i :67

# Change port in .env
CERT_SERVER_PORT=8444
```

### Boot Artifacts Not Found

```bash
# Check volume contents
docker exec certificator-pxe ls -la /srv/certificator/http/boot/

# Deploy manually
docker cp out/netboot/. certificator-pxe:/srv/certificator/http/boot/
```

## Cross-Platform Notes

### Linux

- Full Macvlan support
- Standard interface names (`eth0`, `enp0s3`)
- Best performance and isolation

### Windows (WSL2)

- Use bridge+privileged mode
- Macvlan may not work
- Interface names may differ
- Use Docker Desktop

### macOS

- Use bridge+privileged mode
- Macvlan not supported
- Limited network features
- Use Docker Desktop

## Security Considerations

1. **Privileged Mode**: PXE server requires privileged mode for DHCP. This is unavoidable but limits isolation.

2. **Network Access**: PXE server has direct network access. Ensure firewall rules are configured.

3. **Key Storage**: Signing keys are mounted read-only. Consider using Docker secrets for production.

4. **Updates**: Regularly update base images:
   ```bash
   docker-compose pull
   docker-compose up -d --build
   ```

## Production Deployment

For production:

1. Use Macvlan network for proper isolation
2. Set up HTTPS/TLS for API server
3. Configure firewall rules
4. Set up log rotation
5. Configure backups
6. Use Docker secrets for sensitive data
7. Monitor container health
8. Set resource limits in docker-compose.yml

Example resource limits:

```yaml
services:
  certificator-server:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
```

## Support

For issues or questions:
- Check logs: `docker-compose logs`
- Review configuration: `.env` and generated configs
- See main documentation: `docs/` directory

