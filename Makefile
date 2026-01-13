.PHONY: help install-server setup-pxe build-iso deploy-netboot generate-keys create-token install-app install-server-app test clean docker-deploy docker-stop docker-logs docker-build

help:
	@echo "Certificator - Hardware Testing & Certification Suite"
	@echo ""
	@echo "Available targets:"
	@echo "  install-server      - Install server on Arch Linux"
	@echo "  setup-pxe          - Configure PXE boot server"
	@echo "  build-iso           - Build live ISO image"
	@echo "  deploy-netboot     - Deploy netboot artifacts to PXE server"
	@echo "  generate-keys       - Generate Ed25519 signing keypair"
	@echo "  create-token        - Generate upload token"
	@echo "  install-app         - Install Python application (dev)"
	@echo "  install-server-app  - Install server application (dev)"
	@echo "  test                - Run tests"
	@echo "  clean               - Clean build artifacts"
	@echo ""
	@echo "Docker targets:"
	@echo "  docker-deploy       - Deploy using Docker (interactive)"
	@echo "  docker-stop         - Stop Docker containers"
	@echo "  docker-logs         - View Docker container logs"
	@echo "  docker-build        - Build Docker images"
	@echo ""

install-server:
	sudo ./scripts/install-server.sh

setup-pxe:
	sudo ./scripts/setup-pxe.sh

build-iso:
	./scripts/build-iso.sh

deploy-netboot:
	sudo ./scripts/deploy-netboot.sh

generate-keys:
	./scripts/generate-keys.sh

create-token:
	./scripts/create-token.sh

install-app:
	cd app && python -m venv venv && source venv/bin/activate && pip install -e ".[dev]"

install-server-app:
	cd server && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt

test:
	cd app && source venv/bin/activate && pytest

clean:
	rm -rf out/ iso/work/ iso/out/
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

docker-deploy:
	./scripts/docker-deploy.sh

docker-stop:
	./scripts/docker-stop.sh

docker-logs:
	docker-compose logs -f

docker-build:
	docker-compose build

