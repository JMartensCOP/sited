# Certificator

**Free, Open-Source Hardware Testing & Certification Suite**

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

Certificator is a PXE-bootable hardware testing and certification platform built on Arch Linux. It runs standardized hardware diagnostics and generates tamper-evident certificate bundles with Ed25519 signatures.

## Features

- 🌐 **PXE/iPXE Boot** - Network boot for testing machines without touching local storage
- 🔒 **Tamper-Evident Certificates** - Ed25519 signed bundles with PDF + JSON output
- 📴 **Offline Capable** - Full functionality without network; queue uploads for later
- 🔌 **Modular Tests** - Plugin architecture for CPU, RAM, storage, GPU, network, USB, battery, sensors
- 🖥️ **Fool-Proof TUI** - Simple terminal interface that auto-starts on boot
- 🏢 **Self-Hosted Server** - Receive, store, search, and verify certificates

## Quick Start

### Test on a Single Machine (USB Boot)

```bash
# Build the ISO
cd iso && ./build.sh

# Write to USB
sudo dd if=out/certificator-*.iso of=/dev/sdX bs=4M status=progress

# Boot target machine from USB
# TUI will auto-start
```

### Deploy PXE Boot Environment

```bash
# See docs/03-PXE-BOOT.md for full setup

# 1. Install dnsmasq and nginx
sudo pacman -S dnsmasq nginx

# 2. Copy PXE configs
sudo cp pxe/dnsmasq/* /etc/dnsmasq.d/
sudo cp pxe/nginx/* /etc/nginx/conf.d/

# 3. Build and deploy boot artifacts
./scripts/build-netboot.sh
sudo cp -r out/netboot/* /srv/certificator/http/boot/

# 4. Start services
sudo systemctl enable --now dnsmasq nginx

# 5. PXE boot target machines
```

### Run the Server

```bash
cd server

# Create virtual environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize database
alembic upgrade head

# Generate upload token
python -c "import secrets; print(f'Upload token: {secrets.token_urlsafe(32)}')"

# Start server
uvicorn certificator_server.main:app --host 0.0.0.0 --port 8443
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      TARGET MACHINE                              │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │              Certificator (Arch Linux Live)              │   │
│   │   ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐   │   │
│   │   │   TUI   │──│  Tests   │──│  Signer  │──│Upload  │   │   │
│   │   └─────────┘  └──────────┘  └──────────┘  └────────┘   │   │
│   └─────────────────────────────────────────────────────────┘   │
└───────────────────────────────│──────────────────────────────────┘
                                │ HTTPS
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CERTIFICATOR SERVER                          │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│   │  Upload  │  │  Search  │  │  Verify  │  │   Web UI     │   │
│   │   API    │  │   API    │  │   API    │  │              │   │
│   └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │
│                         │                                        │
│   ┌─────────────────────┴───────────────────────────────────┐   │
│   │                PostgreSQL / SQLite                       │   │
│   │                Bundle Storage (filesystem)               │   │
│   └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Certificate Bundle Contents

```
2026-01-12-SITE01-ABC123-quick-PASS.zip
├── manifest.json          # Top-level manifest (signed)
├── inventory.json         # Hardware inventory
├── tests/                 # Individual test results
│   ├── cpu_info.json
│   ├── storage_smart.json
│   └── ...
├── logs/
│   ├── structured.log     # JSON-lines log
│   └── plain.log          # Human-readable log
├── certificate.pdf        # Printable certificate
├── signature.json         # Ed25519 signature
└── publickey.pem          # Verification key
```

## Test Profiles

| Profile | Duration | Tests | Use Case |
|---------|----------|-------|----------|
| Quick | ~5 min | 9 | Fast verification |
| Full | ~30 min | 21 | Comprehensive testing |
| Diag | ~2 min | 9 | Inventory only |

## Documentation

| Document | Description |
|----------|-------------|
| [Executive Summary](docs/01-EXECUTIVE-SUMMARY.md) | Project overview |
| [Architecture](docs/02-ARCHITECTURE.md) | System design |
| [PXE Boot Setup](docs/03-PXE-BOOT.md) | Network boot configuration |
| [Repository Structure](docs/04-REPO-STRUCTURE.md) | Code organization |
| [Test Modules](docs/05-TEST-MODULES.md) | Test specifications |
| [JSON Schemas](docs/06-JSON-SCHEMAS.md) | Data format schemas |
| [Certificate Spec](docs/07-CERTIFICATE-SPEC.md) | Bundle format & signing |
| [Server API](docs/08-SERVER-API.md) | REST API documentation |
| [Key Management](docs/09-KEY-MANAGEMENT.md) | Signing key handling |
| [Roadmap](docs/10-ROADMAP.md) | Implementation phases |
| [Acceptance Tests](docs/11-ACCEPTANCE-TESTS.md) | Test checklist |

## Requirements

### Target Machine
- x86_64 architecture
- 2GB+ RAM
- PXE boot capability (or USB boot)
- BIOS or UEFI

### PXE Server
- Linux (Arch, Ubuntu, etc.)
- dnsmasq (DHCP + TFTP)
- nginx (HTTP boot server)
- ~500MB for boot artifacts

### Certificator Server
- Python 3.11+
- PostgreSQL or SQLite
- 1GB+ storage per 1000 certificates

## Development

```bash
# Clone repository
git clone https://github.com/yourorg/certificator.git
cd certificator

# Set up development environment
make dev-setup

# Run tests
make test

# Build ISO
make iso

# Run server locally
make run-server
```

## Security

- **Signing**: Ed25519 (PyNaCl)
- **Transport**: TLS 1.3
- **Auth**: Bearer tokens (upload), optional mTLS
- **No telemetry**: All data stays on your infrastructure

See [Key Management Guide](docs/09-KEY-MANAGEMENT.md) for key rotation and compromise response procedures.

## License

This project is licensed under the **GNU Affero General Public License v3.0** - see [LICENSE](LICENSE) for details.

This means:
- ✅ Use commercially
- ✅ Modify and distribute
- ✅ Private use
- ⚠️ Disclose source for network use
- ⚠️ License derivatives under AGPL

## Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Acknowledgments

- [Arch Linux](https://archlinux.org/) - Base operating system
- [archiso](https://wiki.archlinux.org/title/Archiso) - ISO build tools
- [iPXE](https://ipxe.org/) - Network boot firmware
- [Textual](https://textual.textualize.io/) - TUI framework
- [FastAPI](https://fastapi.tiangolo.com/) - API framework
- [PyNaCl](https://pynacl.readthedocs.io/) - Cryptography library

