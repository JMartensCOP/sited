# Acceptance Tests Checklist

## Overview

This document defines acceptance criteria for each release milestone. All tests must pass before release.

## Test Environment Requirements

### Hardware
- 1x BIOS-only machine (legacy desktop)
- 1x UEFI machine (modern desktop/laptop)
- 1x Laptop with battery
- 1x Machine with NVMe storage
- 1x Machine with SATA storage
- Network switch with DHCP capability

### Software
- PXE server (dnsmasq + nginx)
- Certificator server instance
- USB drive for offline testing

---

## MVP (v0.1.0) Acceptance Tests

### AT-001: ISO Boot - BIOS
| ID | AT-001 |
|----|--------|
| **Title** | ISO boots on BIOS machine |
| **Priority** | P0 |
| **Preconditions** | BIOS machine, USB with ISO |
| **Steps** | 1. Write ISO to USB<br>2. Boot machine from USB<br>3. Wait for boot |
| **Expected** | TUI main menu appears within 2 minutes |
| **Pass Criteria** | Main menu visible, all options selectable |

### AT-002: ISO Boot - UEFI
| ID | AT-002 |
|----|--------|
| **Title** | ISO boots on UEFI machine |
| **Priority** | P0 |
| **Preconditions** | UEFI machine (Secure Boot disabled), USB with ISO |
| **Steps** | 1. Write ISO to USB<br>2. Boot machine from USB<br>3. Wait for boot |
| **Expected** | TUI main menu appears within 2 minutes |
| **Pass Criteria** | Main menu visible, all options selectable |

### AT-003: Inventory Collection
| ID | AT-003 |
|----|--------|
| **Title** | Hardware inventory is complete and accurate |
| **Priority** | P0 |
| **Preconditions** | Booted into Certificator |
| **Steps** | 1. Run inventory collection<br>2. Review JSON output |
| **Expected** | inventory.json contains correct CPU, RAM, storage, network info |
| **Pass Criteria** | - CPU model matches actual<br>- RAM total matches actual<br>- All disks listed<br>- Network interfaces listed |

### AT-004: Test Execution - All Pass
| ID | AT-004 |
|----|--------|
| **Title** | All MVP tests execute and pass on healthy hardware |
| **Priority** | P0 |
| **Preconditions** | Booted into Certificator, healthy hardware |
| **Steps** | 1. Start Quick Test profile<br>2. Wait for completion |
| **Expected** | All 5 tests show PASS status |
| **Pass Criteria** | - cpu_info: PASS<br>- ram_info: PASS<br>- storage_smart: PASS<br>- network_info: PASS<br>- usb_enumerate: PASS |

### AT-005: Test Execution - Handles Failure
| ID | AT-005 |
|----|--------|
| **Title** | Test framework handles test failures gracefully |
| **Priority** | P0 |
| **Preconditions** | Machine with known failing SMART drive (or simulated) |
| **Steps** | 1. Start Quick Test<br>2. Wait for completion |
| **Expected** | storage_smart shows FAIL, other tests continue |
| **Pass Criteria** | - Failed test marked FAIL<br>- Other tests still run<br>- Overall status is FAIL<br>- Error details captured |

### AT-006: Certificate Generation - PDF
| ID | AT-006 |
|----|--------|
| **Title** | PDF certificate is generated and readable |
| **Priority** | P0 |
| **Preconditions** | Tests completed |
| **Steps** | 1. Complete test run<br>2. Extract certificate.pdf from bundle<br>3. Open in PDF viewer |
| **Expected** | PDF opens, contains correct information |
| **Pass Criteria** | - PDF opens without error<br>- System info correct<br>- Test results table present<br>- QR code visible<br>- Status clearly shown |

### AT-007: Certificate Generation - Signature
| ID | AT-007 |
|----|--------|
| **Title** | Ed25519 signature is valid |
| **Priority** | P0 |
| **Preconditions** | Bundle generated |
| **Steps** | 1. Run `cert-verify bundle.zip`<br>2. Review output |
| **Expected** | Signature verification passes |
| **Pass Criteria** | - "Signature valid" message<br>- All file hashes verified<br>- No errors |

### AT-008: Certificate Generation - Bundle Structure
| ID | AT-008 |
|----|--------|
| **Title** | Bundle ZIP structure is correct |
| **Priority** | P0 |
| **Preconditions** | Bundle generated |
| **Steps** | 1. Extract bundle.zip<br>2. Verify contents |
| **Expected** | All required files present with correct naming |
| **Pass Criteria** | Contains:<br>- manifest.json<br>- inventory.json<br>- tests/*.json<br>- logs/<br>- certificate.pdf<br>- signature.json<br>- publickey.pem |

### AT-009: Upload - Success
| ID | AT-009 |
|----|--------|
| **Title** | Bundle uploads successfully to server |
| **Priority** | P0 |
| **Preconditions** | Server running, network connected, valid token |
| **Steps** | 1. Complete tests<br>2. Click "Upload"<br>3. Wait for confirmation |
| **Expected** | Upload succeeds, confirmation shown |
| **Pass Criteria** | - TUI shows "Upload successful"<br>- Server confirms receipt<br>- Bundle appears in server UI |

### AT-010: Server - Search
| ID | AT-010 |
|----|--------|
| **Title** | Can search and find certificate on server |
| **Priority** | P0 |
| **Preconditions** | Bundle uploaded |
| **Steps** | 1. Open server web UI<br>2. Search by serial number |
| **Expected** | Certificate found and details viewable |
| **Pass Criteria** | - Search returns result<br>- Click shows details<br>- PDF downloadable |

---

## v1.0.0 Acceptance Tests

### AT-101: PXE Boot - BIOS
| ID | AT-101 |
|----|--------|
| **Title** | PXE boot works on BIOS machine |
| **Priority** | P0 |
| **Preconditions** | PXE server configured, BIOS machine on network |
| **Steps** | 1. Set machine to PXE boot<br>2. Power on<br>3. Wait for boot |
| **Expected** | iPXE menu appears, can select profile, boots to TUI |
| **Pass Criteria** | - DHCP received<br>- iPXE loads<br>- Menu displayed<br>- Selection works<br>- TUI appears |

### AT-102: PXE Boot - UEFI
| ID | AT-102 |
|----|--------|
| **Title** | PXE boot works on UEFI machine |
| **Priority** | P0 |
| **Preconditions** | PXE server configured, UEFI machine (Secure Boot off) |
| **Steps** | 1. Set machine to PXE boot<br>2. Power on<br>3. Wait for boot |
| **Expected** | iPXE menu appears, can select profile, boots to TUI |
| **Pass Criteria** | Same as AT-101 |

### AT-103: iPXE Menu
| ID | AT-103 |
|----|--------|
| **Title** | iPXE menu offers all options |
| **Priority** | P0 |
| **Preconditions** | PXE booting |
| **Steps** | 1. Boot via PXE<br>2. Review menu options |
| **Expected** | Menu shows Quick, Full, Diag, Offline options |
| **Pass Criteria** | - All 4 options visible<br>- Keyboard selection works<br>- Auto-timeout works |

### AT-104: Profile - Quick
| ID | AT-104 |
|----|--------|
| **Title** | Quick profile completes in expected time |
| **Priority** | P0 |
| **Preconditions** | PXE boot, select Quick |
| **Steps** | 1. Select Quick Test<br>2. Time from start to finish |
| **Expected** | Completes in < 10 minutes |
| **Pass Criteria** | - All quick tests run<br>- Total time < 10 min<br>- Results valid |

### AT-105: Profile - Full
| ID | AT-105 |
|----|--------|
| **Title** | Full profile runs all tests |
| **Priority** | P0 |
| **Preconditions** | PXE boot, select Full |
| **Steps** | 1. Select Full Test<br>2. Wait for completion |
| **Expected** | All extended tests run |
| **Pass Criteria** | - 15+ tests executed<br>- Stress tests completed<br>- Surface scan run |

### AT-106: Offline Mode
| ID | AT-106 |
|----|--------|
| **Title** | Offline mode works without network |
| **Priority** | P0 |
| **Preconditions** | Boot from USB (no network), or select Offline in iPXE |
| **Steps** | 1. Boot offline<br>2. Run tests<br>3. Export to USB |
| **Expected** | Tests run, bundle saved to USB |
| **Pass Criteria** | - No network errors<br>- Tests complete<br>- USB contains bundle<br>- Bundle verifies |

### AT-107: USB Config Key
| ID | AT-107 |
|----|--------|
| **Title** | USB config key is detected and used |
| **Priority** | P0 |
| **Preconditions** | USB with CERT-KEY label and config files |
| **Steps** | 1. Insert USB before boot<br>2. Boot via PXE<br>3. Verify config loaded |
| **Expected** | Site config from USB is used |
| **Pass Criteria** | - USB detected<br>- site_id from USB config<br>- Signing key from USB used |

### AT-108: Network Interruption
| ID | AT-108 |
|----|--------|
| **Title** | System handles network loss gracefully |
| **Priority** | P0 |
| **Preconditions** | Running tests, network connected |
| **Steps** | 1. Start tests<br>2. Disconnect network mid-test<br>3. Reconnect after tests<br>4. Attempt upload |
| **Expected** | Tests complete, upload retries and succeeds |
| **Pass Criteria** | - Tests not interrupted<br>- Retry queue activated<br>- Upload succeeds after reconnect |

### AT-109: Server Verification UI
| ID | AT-109 |
|----|--------|
| **Title** | Server can verify uploaded bundle |
| **Priority** | P0 |
| **Preconditions** | Bundle uploaded |
| **Steps** | 1. Go to /verify in web UI<br>2. Enter certificate ID<br>3. View result |
| **Expected** | Verification result shown |
| **Pass Criteria** | - Signature validity shown<br>- File integrity confirmed<br>- Certificate details displayed |

### AT-110: Three Device Types
| ID | AT-110 |
|----|--------|
| **Title** | System works on diverse hardware |
| **Priority** | P0 |
| **Preconditions** | 3 different device types available |
| **Steps** | 1. Test on desktop (BIOS)<br>2. Test on desktop (UEFI)<br>3. Test on laptop |
| **Expected** | All three produce valid certificates |
| **Pass Criteria** | - Each device completes tests<br>- Each certificate valid<br>- Device-specific tests work (battery on laptop) |

---

## Test Result Recording

### Template
```
Test ID: AT-XXX
Date: YYYY-MM-DD
Tester: Name
Hardware: Model/Serial
Result: PASS / FAIL / BLOCKED

Notes:
- 

Evidence:
- Screenshot: 
- Log file: 
- Bundle: 
```

### Summary Matrix

| Test ID | v0.1 Target | v1.0 Target | Status |
|---------|-------------|-------------|--------|
| AT-001 | ✓ | ✓ | |
| AT-002 | ✓ | ✓ | |
| AT-003 | ✓ | ✓ | |
| AT-004 | ✓ | ✓ | |
| AT-005 | ✓ | ✓ | |
| AT-006 | ✓ | ✓ | |
| AT-007 | ✓ | ✓ | |
| AT-008 | ✓ | ✓ | |
| AT-009 | ✓ | ✓ | |
| AT-010 | ✓ | ✓ | |
| AT-101 | | ✓ | |
| AT-102 | | ✓ | |
| AT-103 | | ✓ | |
| AT-104 | | ✓ | |
| AT-105 | | ✓ | |
| AT-106 | | ✓ | |
| AT-107 | | ✓ | |
| AT-108 | | ✓ | |
| AT-109 | | ✓ | |
| AT-110 | | ✓ | |

---

## Automated Test Scripts

### Boot Verification (manual trigger)
```bash
#!/bin/bash
# test-boot.sh - Verify boot completes
# Run from serial console or SSH after boot

TIMEOUT=180  # 3 minutes

echo "Waiting for certificator service..."
for i in $(seq 1 $TIMEOUT); do
    if systemctl is-active certificator.service >/dev/null 2>&1; then
        echo "PASS: Service started in ${i}s"
        exit 0
    fi
    sleep 1
done

echo "FAIL: Service did not start within ${TIMEOUT}s"
exit 1
```

### Bundle Verification
```bash
#!/bin/bash
# test-bundle.sh - Verify bundle integrity

BUNDLE="$1"
if [ -z "$BUNDLE" ]; then
    echo "Usage: $0 <bundle.zip>"
    exit 1
fi

echo "Testing bundle: $BUNDLE"

# Check file exists
if [ ! -f "$BUNDLE" ]; then
    echo "FAIL: Bundle not found"
    exit 1
fi

# Check ZIP integrity
if ! unzip -t "$BUNDLE" >/dev/null 2>&1; then
    echo "FAIL: ZIP corrupted"
    exit 1
fi
echo "PASS: ZIP integrity"

# Check required files
REQUIRED="manifest.json inventory.json certificate.pdf signature.json"
for f in $REQUIRED; do
    if ! unzip -l "$BUNDLE" | grep -q "$f"; then
        echo "FAIL: Missing $f"
        exit 1
    fi
done
echo "PASS: Required files present"

# Verify signature
if ! cert-verify "$BUNDLE" >/dev/null 2>&1; then
    echo "FAIL: Signature verification"
    exit 1
fi
echo "PASS: Signature valid"

echo ""
echo "=== ALL TESTS PASSED ==="
```

### API Health Check
```bash
#!/bin/bash
# test-api.sh - Verify server API endpoints

SERVER="${1:-https://localhost:8443}"

echo "Testing server: $SERVER"

# Health endpoint
if curl -sf "$SERVER/api/v1/health" >/dev/null; then
    echo "PASS: Health endpoint"
else
    echo "FAIL: Health endpoint"
    exit 1
fi

# Profiles endpoint
if curl -sf "$SERVER/api/v1/profiles" | jq -e '.profiles | length > 0' >/dev/null; then
    echo "PASS: Profiles endpoint"
else
    echo "FAIL: Profiles endpoint"
    exit 1
fi

# Certificates endpoint (empty is OK)
if curl -sf "$SERVER/api/v1/certificates" | jq -e '.total >= 0' >/dev/null; then
    echo "PASS: Certificates endpoint"
else
    echo "FAIL: Certificates endpoint"
    exit 1
fi

echo ""
echo "=== ALL API TESTS PASSED ==="
```

---

## Performance Benchmarks

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| Boot to TUI (ISO) | < 60s | Stopwatch from BIOS POST |
| Boot to TUI (PXE) | < 90s | Stopwatch from DHCP |
| Quick profile duration | < 5 min | TUI timer |
| Full profile duration | < 35 min | TUI timer |
| Bundle generation | < 10s | Log timestamps |
| Upload (10MB bundle) | < 30s | Log timestamps |
| Signature verification | < 1s | cert-verify timer |

---

## Regression Test Suite

Run before each release:

```bash
#!/bin/bash
# regression-suite.sh

echo "=== Certificator Regression Suite ==="
echo "Date: $(date)"
echo ""

PASS=0
FAIL=0

run_test() {
    echo -n "Testing $1... "
    if "$@" >/dev/null 2>&1; then
        echo "PASS"
        ((PASS++))
    else
        echo "FAIL"
        ((FAIL++))
    fi
}

# Unit tests
run_test pytest app/tests/ -q

# Schema validation
run_test python -c "from certificator.schemas.validator import *; print('OK')"

# Bundle verification
run_test ./scripts/test-bundle.sh examples/bundles/sample-bundle.zip

# API tests (if server running)
if curl -sf http://localhost:8443/api/v1/health >/dev/null 2>&1; then
    run_test ./scripts/test-api.sh http://localhost:8443
fi

echo ""
echo "=== Results ==="
echo "Passed: $PASS"
echo "Failed: $FAIL"

if [ $FAIL -gt 0 ]; then
    exit 1
fi
```

