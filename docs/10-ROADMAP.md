# Implementation Roadmap

## Phase Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CERTIFICATOR ROADMAP                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  MVP (v0.1)          v1.0                v1.5                v2.0           │
│  ══════════          ════                ════                ════           │
│  4-6 weeks           +4 weeks            +4 weeks            +6 weeks       │
│                                                                             │
│  ┌──────────┐        ┌──────────┐        ┌──────────┐        ┌──────────┐  │
│  │ Core app │        │ Full PXE │        │ Advanced │        │ Extended │  │
│  │ 5 tests  │───────▶│ 15 tests │───────▶│ features │───────▶│ ecosystem│  │
│  │ Basic UI │        │ Web UI   │        │ Plugins  │        │ API v2   │  │
│  │ Signing  │        │ Profiles │        │ HA       │        │ Audit    │  │
│  └──────────┘        └──────────┘        └──────────┘        └──────────┘  │
│                                                                             │
│  Deliverables:       Deliverables:       Deliverables:       Deliverables: │
│  • ISO build         • Full PXE stack    • Web kiosk mode    • Plugin SDK  │
│  • TUI app           • Server web UI     • SMB/NFS upload    • REST API v2 │
│  • 5 core tests      • Test profiles     • HSM support       • Audit logs  │
│  • PDF + JSON        • Config fetch      • Multi-site        • Analytics   │
│  • Ed25519 sign      • Full test suite   • Redundancy        • Mobile app  │
│  • HTTP upload       • USB config key    • Offline sync      │             │
│  • Basic server      • Verification UI   │                   │             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## MVP (v0.1.0) - 4-6 Weeks

**Goal**: Minimum viable product that can boot, test, sign, and upload.

### Week 1-2: Foundation

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| Set up repository structure | P0 | 2h | - |
| Create archiso base profile | P0 | 4h | - |
| Build Python app skeleton | P0 | 4h | - |
| Implement config module (cmdline parsing) | P0 | 4h | - |
| Implement inventory collection | P0 | 8h | - |
| Create JSON schemas | P0 | 4h | - |
| Set up development environment docs | P1 | 2h | - |

**Deliverables Week 2:**
- [ ] ISO boots to shell
- [ ] `certificator --inventory` outputs JSON
- [ ] Repository structure complete

### Week 3-4: Core Tests & Signing

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| Implement test runner framework | P0 | 8h | - |
| Create CPU info test | P0 | 4h | - |
| Create RAM info test | P0 | 4h | - |
| Create Storage SMART test | P0 | 6h | - |
| Create Network info test | P0 | 4h | - |
| Create USB enumerate test | P0 | 2h | - |
| Implement Ed25519 signing | P0 | 6h | - |
| Implement bundle creation | P0 | 4h | - |
| Create PDF generator | P1 | 8h | - |

**Deliverables Week 4:**
- [ ] 5 tests run and produce JSON
- [ ] Bundle created with manifest.json
- [ ] Signature verifies
- [ ] Basic PDF generated

### Week 5-6: UI & Server

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| Create TUI with Textual | P0 | 16h | - |
| TUI: Main menu screen | P0 | 4h | - |
| TUI: Test progress screen | P0 | 6h | - |
| TUI: Results screen | P0 | 4h | - |
| Create minimal FastAPI server | P0 | 8h | - |
| Server: Upload endpoint | P0 | 4h | - |
| Server: Basic search UI | P1 | 8h | - |
| Implement HTTPS uploader | P0 | 6h | - |
| systemd units for autostart | P0 | 4h | - |
| End-to-end testing | P0 | 8h | - |

**Deliverables Week 6:**
- [ ] TUI boots and runs tests
- [ ] Bundle uploads to server
- [ ] Server stores and indexes bundles
- [ ] Can search by serial number

### MVP Exit Criteria

- [ ] ISO boots on BIOS test machine
- [ ] ISO boots on UEFI test machine  
- [ ] All 5 MVP tests pass on reference hardware
- [ ] PDF certificate readable and correct
- [ ] Signature verifies with cert-verify tool
- [ ] Bundle uploads to server successfully
- [ ] Server UI shows uploaded certificate

---

## v1.0.0 - +4 Weeks (After MVP)

**Goal**: Production-ready with full PXE stack and test suite.

### Week 7-8: PXE Infrastructure

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| Set up dnsmasq DHCP+TFTP | P0 | 4h | - |
| Configure nginx for boot artifacts | P0 | 2h | - |
| Build iPXE binaries | P0 | 2h | - |
| Create iPXE menu script | P0 | 4h | - |
| Test BIOS PXE boot | P0 | 4h | - |
| Test UEFI PXE boot | P0 | 4h | - |
| Document PXE setup | P0 | 4h | - |
| Implement config fetch from server | P1 | 6h | - |

### Week 9-10: Extended Tests & Profiles

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| CPU stress test (full) | P0 | 4h | - |
| RAM extended test | P0 | 4h | - |
| NVMe health test | P0 | 4h | - |
| Storage surface scan | P1 | 6h | - |
| Storage performance test | P1 | 6h | - |
| GPU detection test | P0 | 4h | - |
| Vulkan smoke test | P1 | 4h | - |
| Network iperf test | P1 | 4h | - |
| Battery info test | P0 | 2h | - |
| Sensors test | P0 | 2h | - |
| Create Quick profile | P0 | 2h | - |
| Create Full profile | P0 | 2h | - |
| Create Diag profile | P0 | 2h | - |
| Profile selection in TUI | P0 | 4h | - |
| Profile selection in iPXE | P0 | 2h | - |

### Week 11-12: Server Enhancement & USB Config

| Task | Priority | Effort | Owner |
|------|----------|--------|-------|
| Server: Full search filters | P0 | 6h | - |
| Server: Certificate detail view | P0 | 4h | - |
| Server: PDF viewer/download | P0 | 4h | - |
| Server: Verification endpoint | P0 | 6h | - |
| Server: Verification UI page | P1 | 4h | - |
| Server: Config distribution endpoint | P0 | 4h | - |
| Implement USB config key detection | P0 | 6h | - |
| USB export functionality | P0 | 4h | - |
| Upload retry service | P0 | 4h | - |
| Offline mode toggle | P0 | 4h | - |
| Production hardening | P0 | 8h | - |
| Documentation update | P0 | 8h | - |

### v1.0 Exit Criteria

- [ ] Full PXE boot works (BIOS + UEFI)
- [ ] iPXE menu functional
- [ ] 15+ tests available
- [ ] 3 test profiles working
- [ ] USB config key works
- [ ] USB export works
- [ ] Upload retry handles disconnection
- [ ] Server UI complete
- [ ] Signature verification via UI
- [ ] 3+ different hardware types tested

---

## v1.5.0 - +4 Weeks

**Goal**: Enterprise features and reliability.

### Features

| Feature | Description | Effort |
|---------|-------------|--------|
| Web kiosk mode | Chromium-based UI option | 16h |
| SMB upload | Windows share support | 8h |
| NFS upload | Unix share support | 6h |
| Multi-site keys | Per-site signing key management | 12h |
| Key rotation UI | Admin UI for key management | 8h |
| Bulk operations | Re-verify multiple bundles | 6h |
| Export reports | CSV/Excel export | 6h |
| PostgreSQL support | Production database | 8h |
| High availability | Redundant server setup docs | 8h |
| Monitoring | Prometheus metrics | 8h |

### v1.5 Exit Criteria

- [ ] Web kiosk mode functional
- [ ] SMB upload works
- [ ] Multi-site deployment documented
- [ ] PostgreSQL migration tested
- [ ] Monitoring dashboard available

---

## v2.0.0 - +6 Weeks

**Goal**: Ecosystem and extensibility.

### Features

| Feature | Description | Effort |
|---------|-------------|--------|
| Plugin SDK | Third-party test plugins | 24h |
| REST API v2 | OpenAPI 3.1, versioned | 16h |
| Webhooks | Event notifications | 8h |
| Audit logging | Compliance logging | 12h |
| Analytics dashboard | Test trends, failure rates | 16h |
| Mobile companion app | View certificates on phone | 40h |
| HSM integration | Hardware security modules | 16h |
| LDAP/SAML auth | Enterprise SSO | 16h |
| Custom branding | White-label support | 8h |
| Internationalization | Multi-language UI | 16h |

---

## Technology Dependencies

### MVP
```
Python >= 3.11
├── textual >= 0.45.0      # TUI
├── pynacl >= 1.5.0        # Ed25519
├── aiohttp >= 3.9.0       # HTTP client
├── reportlab >= 4.0       # PDF
├── pydantic >= 2.0        # Validation
├── jsonschema >= 4.20     # Schema validation
└── structlog >= 23.0      # Logging

FastAPI >= 0.109.0         # Server
├── uvicorn >= 0.27.0
├── sqlalchemy >= 2.0
├── aiosqlite >= 0.19
└── jinja2 >= 3.1

Arch Linux packages:
├── smartmontools          # SMART
├── stress-ng              # CPU stress
├── memtester              # RAM test
├── dmidecode              # System info
├── lshw                   # Hardware list
└── nvme-cli               # NVMe tools
```

### v1.0 Additional
```
dnsmasq                    # DHCP + TFTP
nginx                      # HTTP boot server
iPXE                       # Network boot
iperf3                     # Network test
fio                        # Storage benchmark
vulkan-tools               # GPU test
```

---

## Risk Mitigation

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| UEFI Secure Boot blocks iPXE | High | Medium | Provide signed shim, document disable |
| Hardware not detected | Medium | Medium | Fallback to manual entry, lshw raw dump |
| Network interruption mid-test | Medium | High | Full offline capability, queue uploads |
| PDF rendering issues | Low | Low | Simple layout, test on multiple viewers |
| Key compromise | High | Low | Rotation procedure, revocation, audit |
| Database corruption | High | Low | Regular backups, SQLite WAL mode |

---

## Resource Estimates

### MVP (Solo Developer)
- Calendar time: 6 weeks
- Development hours: ~160h
- Testing hours: ~40h

### v1.0 (Solo Developer)
- Calendar time: +4 weeks
- Development hours: ~120h
- Testing hours: ~40h

### Recommended Team (for faster delivery)
- 1 Backend developer (Python)
- 1 Systems engineer (PXE/Linux)
- 1 QA engineer (part-time)

---

## Milestones Summary

| Version | Target Date | Key Deliverable |
|---------|-------------|-----------------|
| v0.1.0 (MVP) | T+6 weeks | Working ISO + server |
| v0.2.0 | T+8 weeks | PXE boot working |
| v1.0.0 | T+12 weeks | Production ready |
| v1.5.0 | T+16 weeks | Enterprise features |
| v2.0.0 | T+22 weeks | Extensible platform |

