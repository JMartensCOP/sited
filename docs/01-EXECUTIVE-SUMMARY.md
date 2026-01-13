# Certificator - Hardware Testing & Certification Suite
## Executive Summary

### Project Overview
**Certificator** is a free, open-source hardware testing and certification platform designed to boot via PXE/iPXE into an Arch Linux live environment, run standardized hardware diagnostics, and generate tamper-evident certificate bundles.

### Core Value Proposition
- **Network-first deployment**: PXE boot enables testing hundreds of machines without touching local storage
- **Tamper-evident certificates**: Ed25519 signed bundles with deterministic naming provide audit trail
- **Offline-capable**: Full functionality without network; upload queues when connectivity returns
- **Modular testing**: Plugin architecture allows site-specific test profiles
- **Zero-touch operation**: Fool-proof TUI auto-starts; operators need minimal training

### Key Differentiators vs Commercial Solutions
| Feature | Certificator | Blancco | PC-Doctor |
|---------|-------------|---------|-----------|
| Open Source | ✅ | ❌ | ❌ |
| Self-hosted | ✅ | ❌ | ❌ |
| PXE-native | ✅ | Partial | Partial |
| Cost | Free | $$$$$ | $$$$ |
| Custom tests | Plugin API | Limited | Limited |
| Offline mode | ✅ | Limited | ✅ |

### Technology Stack
- **Live OS**: Arch Linux (archiso-based)
- **Boot**: iPXE chainload (UEFI + Legacy BIOS)
- **UI**: Python TUI (Textual) + optional Chromium kiosk
- **Testing**: Python framework + native tools (smartctl, stress-ng, memtester, etc.)
- **Signing**: Ed25519 via PyNaCl
- **Server**: FastAPI + SQLite/PostgreSQL
- **Storage**: Local SQLite + filesystem bundles

### Deployment Model
```
┌─────────────────────────────────────────────────────────────────┐
│                        SITE NETWORK                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐     ┌──────────┐     ┌──────────────────────┐    │
│  │ dnsmasq  │     │  nginx   │     │   Certificator       │    │
│  │ DHCP+PXE │────▶│  HTTP    │────▶│   Server             │    │
│  │ TFTP     │     │  Boot    │     │   (Results+Config)   │    │
│  └──────────┘     └──────────┘     └──────────────────────┘    │
│       │                                      ▲                  │
│       ▼                                      │                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐      │                  │
│  │ Target  │  │ Target  │  │ Target  │──────┘                  │
│  │ Machine │  │ Machine │  │ Machine │   HTTPS Upload          │
│  └─────────┘  └─────────┘  └─────────┘                         │
└─────────────────────────────────────────────────────────────────┘
```

### MVP Scope (4-6 weeks)
1. Arch ISO with TUI auto-start
2. 5 core tests (CPU, RAM, Storage, Network, USB)
3. JSON + PDF certificate generation
4. Ed25519 signing
5. PXE boot (dnsmasq + iPXE)
6. HTTPS upload to minimal server
7. Basic web UI for viewing results

### Success Criteria
- Boot-to-results in <10 minutes for quick profile
- Zero operator training required (follow on-screen prompts)
- Bundles verifiable offline with CLI tool
- Works on BIOS and UEFI machines
- Handles network interruption gracefully

### License
**AGPLv3** - Ensures all deployments contribute improvements back

### Document Index
1. [Executive Summary](01-EXECUTIVE-SUMMARY.md) ← You are here
2. [Architecture](02-ARCHITECTURE.md)
3. [PXE Boot Setup](03-PXE-BOOT.md)
4. [Repository Structure](04-REPO-STRUCTURE.md)
5. [Test Modules](05-TEST-MODULES.md)
6. [JSON Schemas](06-JSON-SCHEMAS.md)
7. [Certificate Specification](07-CERTIFICATE-SPEC.md)
8. [Server API](08-SERVER-API.md)
9. [Key Management](09-KEY-MANAGEMENT.md)
10. [Roadmap](10-ROADMAP.md)
11. [Acceptance Tests](11-ACCEPTANCE-TESTS.md)

