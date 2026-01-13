#!/bin/bash
# Docker deployment script for Certificator
# Checks prerequisites, generates configs, builds images, and starts containers

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Certificator Docker Deployment                        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    echo "Install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check docker-compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}Error: docker-compose is not installed${NC}"
    echo "Install docker-compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# Determine compose command
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    COMPOSE_CMD="docker-compose"
fi

echo -e "${GREEN}✓ Docker and docker-compose found${NC}"

# Check if .env exists
if [ ! -f "$PROJECT_ROOT/.env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    if [ -f "$PROJECT_ROOT/env.template" ]; then
        echo "Copying env.template to .env..."
        cp "$PROJECT_ROOT/env.template" "$PROJECT_ROOT/.env"
        echo -e "${YELLOW}Please edit .env with your network configuration${NC}"
        read -p "Press Enter to continue after editing .env, or Ctrl+C to abort..."
    elif [ -f "$PROJECT_ROOT/.env.example" ]; then
        echo "Copying .env.example to .env..."
        cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env"
        echo -e "${YELLOW}Please edit .env with your network configuration${NC}"
        read -p "Press Enter to continue after editing .env, or Ctrl+C to abort..."
    else
        echo -e "${RED}Error: env.template or .env.example not found${NC}"
        exit 1
    fi
fi

# Generate configuration files
echo -e "${GREEN}[1/6] Generating configuration files...${NC}"
"$SCRIPT_DIR/docker-config-generator.sh"

# Determine network mode
read -p "Use Macvlan network? (recommended for bridged adapters) [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    NETWORK_MODE="macvlan"
    COMPOSE_FILES="-f docker-compose.yml -f docker-compose.macvlan.yml"
else
    NETWORK_MODE="bridge"
    COMPOSE_FILES="-f docker-compose.yml -f docker-compose.bridge.yml"
fi

echo -e "${GREEN}Using $NETWORK_MODE network mode${NC}"

# Create Macvlan network if needed
if [ "$NETWORK_MODE" = "macvlan" ]; then
    echo -e "${GREEN}[2/6] Creating Macvlan network...${NC}"
    source "$PROJECT_ROOT/.env"
    NETWORK_NAME="certificator_pxe-macvlan"
    
    # Check if network exists
    if docker network ls | grep -q "$NETWORK_NAME"; then
        echo -e "${YELLOW}Macvlan network already exists, removing...${NC}"
        docker network rm "$NETWORK_NAME" || true
    fi
    
    # Create network
    docker network create -d macvlan \
        --subnet="${PXE_SUBNET:-192.168.1.0/24}" \
        --gateway="${PXE_GATEWAY:-192.168.1.1}" \
        -o parent="${PXE_INTERFACE:-eth0}" \
        "$NETWORK_NAME" || {
        echo -e "${RED}Failed to create Macvlan network${NC}"
        echo "You may need to run: sudo ip link set $PXE_INTERFACE promisc on"
        exit 1
    }
    
    echo -e "${GREEN}✓ Macvlan network created${NC}"
else
    echo -e "${GREEN}[2/6] Skipping Macvlan (using bridge mode)${NC}"
fi

# Build Docker images
echo -e "${GREEN}[3/6] Building Docker images...${NC}"
cd "$PROJECT_ROOT"
$COMPOSE_CMD $COMPOSE_FILES build

# Start containers
echo -e "${GREEN}[4/6] Starting containers...${NC}"
$COMPOSE_CMD $COMPOSE_FILES up -d

# Wait for services to start
echo -e "${GREEN}[5/6] Waiting for services to start...${NC}"
sleep 5

# Check container status
echo -e "${GREEN}[6/6] Checking container status...${NC}"
$COMPOSE_CMD $COMPOSE_FILES ps

# Deploy boot artifacts if they exist
if [ -d "$PROJECT_ROOT/out/netboot" ]; then
    echo ""
    echo -e "${GREEN}Deploying boot artifacts...${NC}"
    docker cp "$PROJECT_ROOT/out/netboot/." certificator-pxe:/srv/certificator/http/boot/ || {
        echo -e "${YELLOW}Warning: Could not copy boot artifacts. Copy manually:${NC}"
        echo "  docker cp out/netboot/. certificator-pxe:/srv/certificator/http/boot/"
    }
else
    echo -e "${YELLOW}Boot artifacts not found. Build ISO first:${NC}"
    echo "  ./scripts/build-iso.sh"
fi

# Show logs
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║     Deployment Complete!                                  ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Useful commands:${NC}"
echo "  View logs:        $COMPOSE_CMD $COMPOSE_FILES logs -f"
echo "  Stop containers: $COMPOSE_CMD $COMPOSE_FILES down"
echo "  Restart:          $COMPOSE_CMD $COMPOSE_FILES restart"
echo ""
echo -e "${YELLOW}Container status:${NC}"
$COMPOSE_CMD $COMPOSE_FILES ps
echo ""

