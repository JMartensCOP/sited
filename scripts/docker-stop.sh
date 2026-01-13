#!/bin/bash
# Graceful shutdown script for Certificator Docker deployment

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Determine compose command
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    COMPOSE_CMD="docker-compose"
fi

echo -e "${GREEN}Stopping Certificator containers...${NC}"

cd "$PROJECT_ROOT"

# Determine which compose files were used
if docker network ls | grep -q "certificator_pxe-macvlan"; then
    COMPOSE_FILES="-f docker-compose.yml -f docker-compose.macvlan.yml"
    REMOVE_MACVLAN=true
else
    COMPOSE_FILES="-f docker-compose.yml -f docker-compose.bridge.yml"
    REMOVE_MACVLAN=false
fi

# Stop containers
$COMPOSE_CMD $COMPOSE_FILES down

# Optionally remove Macvlan network
if [ "$REMOVE_MACVLAN" = true ]; then
    read -p "Remove Macvlan network? [y/N]: " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker network rm certificator_pxe-macvlan 2>/dev/null || true
        echo -e "${GREEN}✓ Macvlan network removed${NC}"
    else
        echo -e "${YELLOW}Macvlan network preserved${NC}"
    fi
fi

echo -e "${GREEN}✓ Containers stopped${NC}"
echo ""
echo -e "${YELLOW}Note: Volumes are preserved. Data is safe.${NC}"
echo "To remove volumes: $COMPOSE_CMD $COMPOSE_FILES down -v"

