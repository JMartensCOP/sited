# Repository Structure

```
certificator/
│
├── README.md                           # Project overview and quick start
├── LICENSE                             # AGPLv3
├── CONTRIBUTING.md                     # Contribution guidelines
├── CHANGELOG.md                        # Version history
├── .gitignore
├── .editorconfig
│
├── docs/                               # Documentation
│   ├── 01-EXECUTIVE-SUMMARY.md
│   ├── 02-ARCHITECTURE.md
│   ├── 03-PXE-BOOT.md
│   ├── 04-REPO-STRUCTURE.md            # This file
│   ├── 05-TEST-MODULES.md
│   ├── 06-JSON-SCHEMAS.md
│   ├── 07-CERTIFICATE-SPEC.md
│   ├── 08-SERVER-API.md
│   ├── 09-KEY-MANAGEMENT.md
│   ├── 10-ROADMAP.md
│   ├── 11-ACCEPTANCE-TESTS.md
│   └── images/                         # Architecture diagrams (if needed)
│
├── iso/                                # archiso profile and build scripts
│   ├── build.sh                        # Main ISO/netboot build script
│   ├── Makefile                        # Build targets
│   │
│   ├── archiso-profile/                # Custom archiso profile
│   │   ├── airootfs/                   # Files copied to root filesystem
│   │   │   ├── etc/
│   │   │   │   ├── systemd/
│   │   │   │   │   └── system/
│   │   │   │   │       ├── certificator.service
│   │   │   │   │       ├── certificator-uploader.service
│   │   │   │   │       └── getty@tty1.service.d/
│   │   │   │   │           └── override.conf
│   │   │   │   ├── hostname
│   │   │   │   ├── locale.conf
│   │   │   │   └── vconsole.conf
│   │   │   │
│   │   │   ├── root/
│   │   │   │   └── .automated_script.sh   # Auto-run on boot (legacy)
│   │   │   │
│   │   │   └── usr/
│   │   │       └── local/
│   │   │           └── bin/
│   │   │               ├── certificator       # Symlink/wrapper
│   │   │               └── cert-verify        # Verification CLI
│   │   │
│   │   ├── efiboot/                    # EFI boot files
│   │   ├── syslinux/                   # BIOS boot files
│   │   ├── packages.x86_64             # Packages to include
│   │   ├── pacman.conf                 # Pacman configuration
│   │   └── profiledef.sh               # archiso profile definition
│   │
│   └── scripts/
│       ├── post-install.sh             # Post-build customization
│       └── generate-netboot.sh         # Extract netboot artifacts
│
├── app/                                # Main Python application
│   ├── pyproject.toml                  # Python project config (PEP 621)
│   ├── setup.py                        # Legacy setup (if needed)
│   ├── requirements.txt                # Pinned dependencies
│   ├── requirements-dev.txt            # Dev dependencies
│   │
│   ├── certificator/                   # Main package
│   │   ├── __init__.py
│   │   ├── __main__.py                 # Entry point: python -m certificator
│   │   ├── version.py                  # Version info
│   │   │
│   │   ├── cli/                        # Command-line interface
│   │   │   ├── __init__.py
│   │   │   ├── main.py                 # CLI entry points
│   │   │   └── verify.py               # cert-verify command
│   │   │
│   │   ├── tui/                        # Terminal UI (Textual)
│   │   │   ├── __init__.py
│   │   │   ├── app.py                  # Main TUI application
│   │   │   ├── screens/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── main_menu.py        # Main menu screen
│   │   │   │   ├── testing.py          # Test execution screen
│   │   │   │   ├── results.py          # Results display screen
│   │   │   │   ├── export.py           # Export options screen
│   │   │   │   └── settings.py         # Settings screen
│   │   │   ├── widgets/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── progress.py         # Test progress widget
│   │   │   │   ├── status.py           # System status widget
│   │   │   │   └── results_table.py    # Results table widget
│   │   │   └── styles/
│   │   │       └── certificator.tcss   # Textual CSS styling
│   │   │
│   │   ├── core/                       # Core functionality
│   │   │   ├── __init__.py
│   │   │   ├── config.py               # Configuration management
│   │   │   ├── inventory.py            # Hardware inventory collection
│   │   │   ├── runner.py               # Test execution engine
│   │   │   └── models.py               # Pydantic models
│   │   │
│   │   ├── tests/                      # Test plugins (NOT pytest)
│   │   │   ├── __init__.py
│   │   │   ├── base.py                 # Base test class
│   │   │   ├── registry.py             # Test plugin registry
│   │   │   ├── cpu.py                  # CPU tests
│   │   │   ├── memory.py               # RAM tests
│   │   │   ├── storage.py              # Storage tests
│   │   │   ├── gpu.py                  # GPU tests
│   │   │   ├── network.py              # Network tests
│   │   │   ├── usb.py                  # USB tests
│   │   │   ├── battery.py              # Battery tests
│   │   │   └── sensors.py              # Sensor tests
│   │   │
│   │   ├── certificate/                # Certificate generation
│   │   │   ├── __init__.py
│   │   │   ├── generator.py            # Main certificate generator
│   │   │   ├── pdf.py                  # PDF rendering
│   │   │   ├── signer.py               # Ed25519 signing
│   │   │   ├── bundler.py              # ZIP bundle creation
│   │   │   └── qrcode.py               # QR code generation
│   │   │
│   │   ├── upload/                     # Upload handling
│   │   │   ├── __init__.py
│   │   │   ├── manager.py              # Upload queue manager
│   │   │   ├── https.py                # HTTPS upload
│   │   │   ├── smb.py                  # SMB upload (optional)
│   │   │   ├── nfs.py                  # NFS upload (optional)
│   │   │   └── usb.py                  # USB export
│   │   │
│   │   ├── schemas/                    # JSON schemas
│   │   │   ├── __init__.py
│   │   │   ├── manifest.schema.json
│   │   │   ├── inventory.schema.json
│   │   │   ├── test_result.schema.json
│   │   │   ├── config.schema.json
│   │   │   └── validator.py            # Schema validation helpers
│   │   │
│   │   └── utils/                      # Utilities
│   │       ├── __init__.py
│   │       ├── cmdline.py              # Kernel cmdline parsing
│   │       ├── hardware.py             # Hardware detection helpers
│   │       ├── logging.py              # Structured logging setup
│   │       └── crypto.py               # Crypto helpers
│   │
│   └── tests/                          # pytest tests for the app
│       ├── __init__.py
│       ├── conftest.py                 # pytest fixtures
│       ├── test_config.py
│       ├── test_inventory.py
│       ├── test_runner.py
│       ├── test_signer.py
│       ├── test_bundler.py
│       └── test_schemas.py
│
├── server/                             # Central server application
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   ├── docker-compose.yml
│   │
│   ├── certificator_server/            # Server package
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI app entry
│   │   ├── config.py                   # Server configuration
│   │   │
│   │   ├── api/                        # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── router.py               # Main router
│   │   │   ├── upload.py               # /api/upload endpoint
│   │   │   ├── config.py               # /api/config endpoint
│   │   │   ├── verify.py               # /api/verify endpoint
│   │   │   ├── certificates.py         # /api/certificates endpoint
│   │   │   └── auth.py                 # Authentication helpers
│   │   │
│   │   ├── db/                         # Database
│   │   │   ├── __init__.py
│   │   │   ├── models.py               # SQLAlchemy models
│   │   │   ├── session.py              # DB session management
│   │   │   └── migrations/             # Alembic migrations
│   │   │       ├── env.py
│   │   │       └── versions/
│   │   │
│   │   ├── storage/                    # Bundle storage
│   │   │   ├── __init__.py
│   │   │   ├── filesystem.py           # Local filesystem storage
│   │   │   └── s3.py                   # S3 storage (optional)
│   │   │
│   │   ├── web/                        # Web UI
│   │   │   ├── __init__.py
│   │   │   ├── router.py               # Web routes
│   │   │   ├── templates/              # Jinja2 templates
│   │   │   │   ├── base.html
│   │   │   │   ├── index.html
│   │   │   │   ├── search.html
│   │   │   │   ├── certificate.html
│   │   │   │   └── verify.html
│   │   │   └── static/
│   │   │       ├── css/
│   │   │       └── js/
│   │   │
│   │   └── verify/                     # Verification logic
│   │       ├── __init__.py
│   │       └── verifier.py
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_api.py
│
├── pxe/                                # PXE infrastructure configs
│   ├── README.md                       # PXE setup instructions
│   ├── dnsmasq/
│   │   ├── dnsmasq.conf                # Main dnsmasq config
│   │   └── dnsmasq.d/
│   │       └── certificator.conf       # PXE-specific config
│   ├── nginx/
│   │   └── certificator-boot.conf      # Boot server config
│   ├── ipxe/
│   │   ├── menu.ipxe                   # Main boot menu
│   │   └── profiles/
│   │       ├── quick.ipxe
│   │       ├── full.ipxe
│   │       └── offline.ipxe
│   └── systemd/
│       ├── certificator-pxe.service    # PXE service unit
│       └── certificator-pxe.target     # Target for all PXE services
│
├── deploy/                             # Deployment configurations
│   ├── ansible/                        # Ansible playbooks (optional)
│   │   ├── inventory.yml
│   │   ├── site.yml
│   │   └── roles/
│   │       ├── pxe-server/
│   │       └── certificator-server/
│   │
│   ├── docker/
│   │   ├── Dockerfile.app              # App image (for testing)
│   │   ├── Dockerfile.server           # Server image
│   │   └── docker-compose.full.yml     # Full stack compose
│   │
│   └── systemd/                        # Systemd units for bare metal
│       ├── certificator-server.service
│       └── certificator-server.env
│
├── tools/                              # Development and utility tools
│   ├── keygen.py                       # Generate Ed25519 keypairs
│   ├── verify-bundle.py                # Standalone bundle verifier
│   ├── mock-hardware.py                # Mock hardware for testing
│   └── generate-test-bundle.py         # Generate test bundles
│
├── examples/                           # Example configurations
│   ├── config/
│   │   ├── site-config.example.json    # Site configuration example
│   │   └── test-profile.example.json   # Test profile example
│   ├── bundles/
│   │   └── sample-bundle/              # Sample certificate bundle
│   │       ├── manifest.json
│   │       ├── inventory.json
│   │       ├── tests/
│   │       ├── logs/
│   │       ├── certificate.pdf
│   │       └── signature.sig
│   └── pxe/
│       └── menu.ipxe.example
│
└── scripts/                            # Development scripts
    ├── dev-setup.sh                    # Set up dev environment
    ├── build-iso.sh                    # Build ISO
    ├── build-netboot.sh                # Build netboot artifacts
    ├── run-server.sh                   # Run server locally
    ├── run-tui.sh                      # Run TUI locally
    └── test-all.sh                     # Run all tests
```

## Key Files Explained

### ISO Build Files

| File | Purpose |
|------|---------|
| `iso/archiso-profile/packages.x86_64` | List of packages in live image |
| `iso/archiso-profile/profiledef.sh` | archiso profile definition |
| `iso/archiso-profile/airootfs/etc/systemd/system/certificator.service` | Auto-start service |
| `iso/build.sh` | Main build script |

### Application Files

| File | Purpose |
|------|---------|
| `app/certificator/__main__.py` | Entry point |
| `app/certificator/tui/app.py` | TUI application |
| `app/certificator/core/runner.py` | Test execution engine |
| `app/certificator/tests/base.py` | Base class for test plugins |
| `app/certificator/certificate/signer.py` | Ed25519 signing |

### Server Files

| File | Purpose |
|------|---------|
| `server/certificator_server/main.py` | FastAPI application |
| `server/certificator_server/api/upload.py` | Upload endpoint |
| `server/certificator_server/db/models.py` | Database models |

### PXE Files

| File | Purpose |
|------|---------|
| `pxe/dnsmasq/dnsmasq.conf` | DHCP + TFTP config |
| `pxe/nginx/certificator-boot.conf` | HTTP boot server |
| `pxe/ipxe/menu.ipxe` | Boot menu script |

## Package Dependencies

### App (app/requirements.txt)
```
# Core
textual>=0.45.0           # TUI framework
pydantic>=2.0             # Data validation
pynacl>=1.5.0             # Ed25519 crypto
aiohttp>=3.9.0            # Async HTTP client
aiofiles>=23.0            # Async file I/O

# PDF generation
reportlab>=4.0            # PDF creation
qrcode>=7.4               # QR code generation
pillow>=10.0              # Image handling

# Hardware detection
py-cpuinfo>=9.0           # CPU info
psutil>=5.9               # System info

# Utilities
python-dateutil>=2.8
structlog>=23.0           # Structured logging
jsonschema>=4.20          # JSON schema validation
```

### Server (server/requirements.txt)
```
# Web framework
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
python-multipart>=0.0.6   # File uploads

# Database
sqlalchemy>=2.0
alembic>=1.13             # Migrations
aiosqlite>=0.19           # Async SQLite

# Templates
jinja2>=3.1
python-multipart>=0.0.6

# Crypto
pynacl>=1.5.0

# Utilities
pydantic>=2.0
pydantic-settings>=2.0
structlog>=23.0
```

### Development (requirements-dev.txt)
```
# Testing
pytest>=7.4
pytest-asyncio>=0.23
pytest-cov>=4.1
hypothesis>=6.90

# Linting
ruff>=0.1.0
mypy>=1.8

# Formatting
black>=24.0

# Documentation
mkdocs>=1.5
mkdocs-material>=9.5
```

## Build Commands

```bash
# Development setup
make dev-setup           # Create venv, install deps

# ISO/Netboot build
make iso                 # Build full ISO
make netboot             # Build netboot artifacts only

# Testing
make test                # Run all tests
make test-app            # Run app tests
make test-server         # Run server tests
make lint                # Run linters

# Server
make run-server          # Run server locally
make docker-server       # Build server Docker image

# Full stack
make docker-compose      # Run full stack in Docker
```

