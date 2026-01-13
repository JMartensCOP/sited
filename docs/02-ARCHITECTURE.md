# Certificator Architecture

## System Architecture Diagram

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                           CERTIFICATOR ARCHITECTURE                            ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌─────────────────────────────────────────────────────────────────────────┐  ║
║  │                         PXE/BOOT INFRASTRUCTURE                          │  ║
║  │  ┌───────────┐   ┌───────────┐   ┌───────────────────────────────────┐  │  ║
║  │  │  dnsmasq  │   │   nginx   │   │        iPXE Script Engine         │  │  ║
║  │  │ ─────────│   │ ─────────│   │  ┌─────────────────────────────┐  │  │  ║
║  │  │ DHCP     │   │ HTTP/443 │   │  │ Menu: Quick│Full│Diag│Offline│  │  │  ║
║  │  │ TFTP     │──▶│ /boot/*  │──▶│  └─────────────────────────────┘  │  │  ║
║  │  │ PXE opts │   │ squashfs │   │  Chainloads: undionly.kpxe (BIOS) │  │  ║
║  │  └───────────┘   │ vmlinuz  │   │              snponly.efi (UEFI)  │  │  ║
║  │       │          │ initramfs│   └───────────────────────────────────┘  │  ║
║  │       │          └───────────┘                                          │  ║
║  └───────┼─────────────────────────────────────────────────────────────────┘  ║
║          │                                                                    ║
║          ▼                                                                    ║
║  ┌─────────────────────────────────────────────────────────────────────────┐  ║
║  │                      TARGET MACHINE (LIVE ARCH)                          │  ║
║  │  ┌─────────────────────────────────────────────────────────────────┐    │  ║
║  │  │                    CERTIFICATOR APPLICATION                      │    │  ║
║  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │    │  ║
║  │  │  │   TUI    │  │  Test    │  │  Cert    │  │     Uploader     │ │    │  ║
║  │  │  │ (Textual)│  │  Runner  │  │ Generator│  │   (async retry)  │ │    │  ║
║  │  │  │          │  │          │  │          │  │                  │ │    │  ║
║  │  │  │ Start    │──│ CPU      │──│ JSON     │──│ HTTPS POST       │ │    │  ║
║  │  │  │ Results  │  │ RAM      │  │ PDF      │  │ SMB (fallback)   │ │    │  ║
║  │  │  │ Export   │  │ Storage  │  │ Sign     │  │ NFS (fallback)   │ │    │  ║
║  │  │  │ Retry    │  │ GPU      │  │ Bundle   │  │ USB (offline)    │ │    │  ║
║  │  │  └──────────┘  │ Network  │  └──────────┘  └──────────────────┘ │    │  ║
║  │  │       │        │ USB      │        │                │           │    │  ║
║  │  │       │        │ Battery  │        │                │           │    │  ║
║  │  │       │        │ Sensors  │        │                │           │    │  ║
║  │  │       │        └──────────┘        │                │           │    │  ║
║  │  │       │              │             │                │           │    │  ║
║  │  │       ▼              ▼             ▼                ▼           │    │  ║
║  │  │  ┌─────────────────────────────────────────────────────────┐   │    │  ║
║  │  │  │              /run/certificator (tmpfs)                   │   │    │  ║
║  │  │  │  config.json │ results/ │ bundles/ │ upload_queue.db    │   │    │  ║
║  │  │  └─────────────────────────────────────────────────────────┘   │    │  ║
║  │  └─────────────────────────────────────────────────────────────────┘    │  ║
║  └─────────────────────────────────────────────────────────────────────────┘  ║
║          │                                                                    ║
║          │ HTTPS (mTLS optional)                                              ║
║          ▼                                                                    ║
║  ┌─────────────────────────────────────────────────────────────────────────┐  ║
║  │                        CENTRAL SERVER                                    │  ║
║  │  ┌───────────────────────────────────────────────────────────────────┐  │  ║
║  │  │                    FastAPI Application                             │  │  ║
║  │  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐   │  │  ║
║  │  │  │ /api/upload│  │/api/config │  │/api/verify │  │  /ui/*     │   │  │  ║
║  │  │  │            │  │            │  │            │  │            │   │  │  ║
║  │  │  │ POST bundle│  │ GET site   │  │ POST check │  │ Web search │   │  │  ║
║  │  │  │ Auth token │  │ profiles   │  │ signature  │  │ View PDF   │   │  │  ║
║  │  │  └────────────┘  └────────────┘  └────────────┘  └────────────┘   │  │  ║
║  │  └───────────────────────────────────────────────────────────────────┘  │  ║
║  │                              │                                           │  ║
║  │                              ▼                                           │  ║
║  │  ┌───────────────────────────────────────────────────────────────────┐  │  ║
║  │  │                      Data Storage                                  │  │  ║
║  │  │  ┌────────────────────┐    ┌────────────────────────────────────┐ │  │  ║
║  │  │  │ PostgreSQL/SQLite  │    │ /var/lib/certificator/bundles/    │ │  │  ║
║  │  │  │ ─────────────────  │    │ ────────────────────────────────  │ │  │  ║
║  │  │  │ certificates       │    │ 2026/01/12/                       │ │  │  ║
║  │  │  │ sites              │    │   2026-01-12-SITE01-ABC123-quick  │ │  │  ║
║  │  │  │ test_profiles      │    │     -PASS.zip                     │ │  │  ║
║  │  │  │ upload_tokens      │    │   ...                             │ │  │  ║
║  │  │  └────────────────────┘    └────────────────────────────────────┘ │  │  ║
║  │  └───────────────────────────────────────────────────────────────────┘  │  ║
║  └─────────────────────────────────────────────────────────────────────────┘  ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

## Component Responsibilities

### 1. PXE Infrastructure Layer

| Component | Purpose | Technology |
|-----------|---------|------------|
| DHCP Server | Assign IPs, provide PXE options | dnsmasq |
| TFTP Server | Serve iPXE binaries (fallback) | dnsmasq built-in |
| HTTP Server | Serve kernel, initramfs, squashfs | nginx |
| iPXE Scripts | Boot menu, parameter passing | iPXE native |

### 2. Live OS Layer

| Component | Purpose | Technology |
|-----------|---------|------------|
| Arch Base | Minimal live environment | archiso |
| Overlay FS | RAM-backed writable layer | overlayfs |
| Systemd Units | Orchestrate boot sequence | systemd |
| Network Manager | Handle connectivity | systemd-networkd |

### 3. Application Layer

| Component | Purpose | Technology |
|-----------|---------|------------|
| TUI Frontend | User interaction | Python + Textual |
| Test Runner | Execute test plugins | Python asyncio |
| Test Plugins | Individual hardware tests | Python + subprocess |
| Certificate Generator | Create PDF + sign | reportlab + PyNaCl |
| Uploader | Async retry queue | Python + aiohttp |
| Config Manager | Boot params + server fetch | Python |

### 4. Server Layer

| Component | Purpose | Technology |
|-----------|---------|------------|
| API Server | REST endpoints | FastAPI |
| Database | Metadata storage | SQLite (MVP) / PostgreSQL |
| Bundle Storage | Filesystem archive | Organized directories |
| Web UI | Search/view interface | Jinja2 + HTMX |
| Verifier | Signature validation | PyNaCl |

## Data Flow

### Boot Sequence
```
1. Machine powers on
2. PXE ROM requests DHCP
3. dnsmasq returns IP + next-server + filename
4. TFTP: Machine fetches undionly.kpxe (BIOS) or snponly.efi (UEFI)
5. iPXE: Fetches menu script via HTTP
6. iPXE: User/auto selects test profile
7. HTTP: Fetch vmlinuz + initramfs (with embedded squashfs URL)
8. Kernel boots, initramfs mounts squashfs via HTTP
9. systemd starts certificator.service
10. TUI appears, fetches config from server (or uses cmdline)
```

### Test Execution
```
1. TUI: User clicks "Start Test"
2. Runner: Loads test profile (list of tests + params)
3. Runner: Executes each test plugin sequentially
4. Plugin: Runs diagnostics, captures output
5. Plugin: Returns JSON result (pass/fail/warn + metrics)
6. Runner: Aggregates results into results/
7. Generator: Creates manifest.json + inventory.json
8. Generator: Renders certificate.pdf
9. Signer: Signs manifest + file hashes with Ed25519
10. Bundler: Creates deterministic .zip
11. Uploader: Queues for upload (or saves to USB if offline)
```

### Upload/Storage
```
1. Uploader: Reads from queue
2. Uploader: POST to /api/upload with bearer token
3. Server: Validates token + signature
4. Server: Extracts metadata, stores bundle
5. Server: Indexes in database
6. Server: Returns 201 Created
7. Uploader: Marks as uploaded, removes from queue
8. (If offline: retry on network restore)
```

## Security Model

### Trust Boundaries
```
┌──────────────────────────────────────────────────────────┐
│ UNTRUSTED: Target machine hardware                        │
│   - Could be tampered                                     │
│   - Tests observe, don't assume trustworthy               │
├──────────────────────────────────────────────────────────┤
│ TRUSTED: Certificator Live OS (if netboot verified)       │
│   - Squashfs is read-only                                 │
│   - Signing key loaded at boot (not stored on target)     │
├──────────────────────────────────────────────────────────┤
│ TRUSTED: Central Server                                   │
│   - Holds site keys (or references to HSM)                │
│   - Validates uploads                                     │
│   - Controls which keys are valid                         │
└──────────────────────────────────────────────────────────┘
```

### Key Flows
- **Signing Key**: Server → boot param (encrypted) → RAM only → signs bundle → discarded
- **Upload Token**: Server → boot param → used for auth → rotatable
- **Verification Key**: Public, embedded in PDF QR + manifest → anyone can verify

## Failure Modes & Recovery

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Network loss mid-test | Timeout | Continue offline, queue upload |
| Network loss mid-upload | HTTP error | Retry queue with backoff |
| Test crash | Process exit code | Mark ERROR, continue next test |
| Power loss | N/A | Reboot, start fresh (stateless) |
| Server down | Connection refused | Queue locally, retry |
| Invalid signature | Verification fail | Log error, reject bundle |
| Disk full (server) | Write error | Alert, rotate old bundles |

## Scalability Considerations

### Small Site (1-10 machines/day)
- Single dnsmasq + nginx + server on one box
- SQLite database
- Local filesystem storage

### Medium Site (10-100 machines/day)
- Dedicated PXE server
- PostgreSQL database
- Consider S3-compatible storage

### Large Site (100+ machines/day)
- Multiple PXE servers with shared config
- PostgreSQL with read replicas
- S3 + CDN for boot artifacts
- Load balanced API servers

## Technology Choices Rationale

| Choice | Rationale | Alternatives Considered |
|--------|-----------|------------------------|
| Arch Linux | Rolling release, archiso tooling, minimal | Alpine (too minimal), Ubuntu (too heavy) |
| dnsmasq | Combined DHCP+TFTP, simple config | ISC DHCP + tftp-hpa (more complex) |
| iPXE | Scriptable, HTTP boot, UEFI+BIOS | PXELINUX (less flexible) |
| Python | Rapid dev, good HW libraries, Textual TUI | Go (good but less ecosystem), Rust (overkill) |
| FastAPI | Modern async, auto OpenAPI docs | Flask (sync), Django (heavy) |
| Ed25519 | Fast, secure, small signatures | RSA (larger), ECDSA (less modern) |
| Textual | Rich TUI, Python native | urwid (dated), dialog (limited) |
| reportlab | Pure Python PDF generation | WeasyPrint (heavier deps) |

