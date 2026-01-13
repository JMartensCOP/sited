# PXE Boot Setup Guide

## Boot Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            PXE BOOT FLOW                                         │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│   TARGET MACHINE                    PXE SERVER                                  │
│   ══════════════                    ══════════                                  │
│                                                                                 │
│   ┌─────────────┐                                                               │
│   │ Power On    │                                                               │
│   │ PXE ROM     │                                                               │
│   └──────┬──────┘                                                               │
│          │                                                                      │
│          │ DHCP Discover                                                        │
│          │────────────────────────▶ ┌─────────────┐                            │
│          │                          │   dnsmasq   │                            │
│          │◀───────────────────────  │   :67/udp   │                            │
│          │ DHCP Offer               │             │                            │
│          │  - IP address            │ Options:    │                            │
│          │  - next-server           │ 66: server  │                            │
│          │  - filename (iPXE)       │ 67: file    │                            │
│          │                          └─────────────┘                            │
│          │                                                                      │
│          │ TFTP: undionly.kpxe (BIOS)                                          │
│          │   or: snponly.efi (UEFI)                                            │
│          │────────────────────────▶ ┌─────────────┐                            │
│          │◀────────────────────────  │   dnsmasq   │                            │
│          │ iPXE binary              │   :69/udp   │                            │
│   ┌──────┴──────┐                   └─────────────┘                            │
│   │ iPXE Starts │                                                               │
│   │ (chainload) │                                                               │
│   └──────┬──────┘                                                               │
│          │                                                                      │
│          │ HTTP GET /boot/menu.ipxe                                            │
│          │────────────────────────▶ ┌─────────────┐                            │
│          │◀────────────────────────  │    nginx    │                            │
│          │ iPXE script              │   :80/tcp   │                            │
│          │                          └─────────────┘                            │
│   ┌──────┴──────┐                                                               │
│   │ iPXE Menu   │                                                               │
│   │ ┌─────────┐ │                                                               │
│   │ │1. Quick │ │                                                               │
│   │ │2. Full  │ │                                                               │
│   │ │3. Diag  │ │                                                               │
│   │ │4.Offline│ │                                                               │
│   │ └─────────┘ │                                                               │
│   └──────┬──────┘                                                               │
│          │ User selects (or auto after timeout)                                │
│          │                                                                      │
│          │ HTTP GET /boot/vmlinuz                                              │
│          │ HTTP GET /boot/initramfs.img                                        │
│          │────────────────────────▶ ┌─────────────┐                            │
│          │◀────────────────────────  │    nginx    │                            │
│          │ Kernel + Initramfs       │   :80/tcp   │                            │
│          │                          └─────────────┘                            │
│   ┌──────┴──────┐                                                               │
│   │ Kernel Boot │                                                               │
│   │ cmdline:    │                                                               │
│   │  archiso_   │                                                               │
│   │  http_srv   │                                                               │
│   │  cert_*     │                                                               │
│   └──────┬──────┘                                                               │
│          │                                                                      │
│          │ HTTP GET /boot/airootfs.sfs                                         │
│          │────────────────────────▶ ┌─────────────┐                            │
│          │◀────────────────────────  │    nginx    │                            │
│          │ SquashFS (streamed)      │   :80/tcp   │                            │
│          │                          └─────────────┘                            │
│   ┌──────┴──────┐                                                               │
│   │ Root Mount  │                                                               │
│   │ overlayfs   │                                                               │
│   │ (RAM write) │                                                               │
│   └──────┬──────┘                                                               │
│          │                                                                      │
│   ┌──────┴──────┐                                                               │
│   │ systemd     │                                                               │
│   │ certificator│                                                               │
│   │   .service  │                                                               │
│   └──────┬──────┘                                                               │
│          │                                                                      │
│   ┌──────┴──────┐                   ┌─────────────┐                            │
│   │ TUI Ready   │ GET /api/config   │ Certificator│                            │
│   │ Fetch config│──────────────────▶│   Server    │                            │
│   │             │◀──────────────────│   :443/tcp  │                            │
│   └─────────────┘ Site profile      └─────────────┘                            │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Server Directory Layout

```
/srv/certificator/
├── tftp/                          # TFTP root (dnsmasq)
│   ├── undionly.kpxe              # iPXE for BIOS
│   ├── ipxe.efi                   # iPXE for UEFI (alternative)
│   └── snponly.efi                # iPXE for UEFI (SNP driver)
│
├── http/                          # HTTP root (nginx)
│   ├── boot/
│   │   ├── menu.ipxe              # Main iPXE menu script
│   │   ├── profiles/
│   │   │   ├── quick.ipxe         # Quick test profile script
│   │   │   ├── full.ipxe          # Full test profile script
│   │   │   ├── diag.ipxe          # Diagnostics only script
│   │   │   └── offline.ipxe       # Offline mode script
│   │   ├── vmlinuz                # Kernel (from archiso)
│   │   ├── initramfs.img          # Initramfs (from archiso)
│   │   ├── airootfs.sfs           # SquashFS root (from archiso)
│   │   └── airootfs.sfs.sha256    # Checksum for verification
│   │
│   └── config/                    # Dynamic config (optional)
│       └── sites/
│           └── SITE01.json        # Site-specific config
│
└── certs/                         # TLS certificates
    ├── server.crt
    └── server.key
```

## dnsmasq Configuration

### /etc/dnsmasq.d/certificator.conf

```ini
# =============================================================================
# CERTIFICATOR PXE SERVER - dnsmasq configuration
# =============================================================================

# -----------------------------------------------------------------------------
# GENERAL
# -----------------------------------------------------------------------------
# Don't read /etc/resolv.conf - we're just a PXE server
no-resolv

# Don't poll /etc/resolv.conf for changes
no-poll

# Log queries for debugging (disable in production)
log-queries
log-dhcp

# Interface to listen on (adjust to your network interface)
interface=eth0
bind-interfaces

# -----------------------------------------------------------------------------
# DHCP
# -----------------------------------------------------------------------------
# DHCP range - adjust to your network
# Format: start,end,netmask,lease-time
dhcp-range=192.168.1.100,192.168.1.200,255.255.255.0,1h

# Gateway (router)
dhcp-option=option:router,192.168.1.1

# DNS servers
dhcp-option=option:dns-server,192.168.1.1,8.8.8.8

# Set the TFTP server (this machine)
dhcp-option=66,192.168.1.10

# -----------------------------------------------------------------------------
# PXE BOOT OPTIONS
# Architecture detection and appropriate boot file
# -----------------------------------------------------------------------------

# Tag BIOS clients
dhcp-match=set:bios,option:client-arch,0

# Tag UEFI clients (various UEFI arch codes)
dhcp-match=set:efi-x86_64,option:client-arch,7
dhcp-match=set:efi-x86_64,option:client-arch,9
dhcp-match=set:efi-x86,option:client-arch,6

# Boot file for BIOS
dhcp-boot=tag:bios,undionly.kpxe,pxeserver,192.168.1.10

# Boot file for UEFI x86_64
dhcp-boot=tag:efi-x86_64,snponly.efi,pxeserver,192.168.1.10

# Boot file for UEFI x86 (32-bit, rare)
dhcp-boot=tag:efi-x86,snponly.efi,pxeserver,192.168.1.10

# If iPXE is already loaded (chainloaded), serve the menu script via HTTP
# iPXE sets user-class to "iPXE"
dhcp-userclass=set:ipxe,iPXE
dhcp-boot=tag:ipxe,http://192.168.1.10/boot/menu.ipxe

# -----------------------------------------------------------------------------
# TFTP SERVER
# -----------------------------------------------------------------------------
enable-tftp
tftp-root=/srv/certificator/tftp

# Allow TFTP to large files
tftp-max=100

# -----------------------------------------------------------------------------
# LOGGING
# -----------------------------------------------------------------------------
log-facility=/var/log/dnsmasq.log
```

### Alternative: ISC Kea DHCP (for larger deployments)

```json
{
  "Dhcp4": {
    "interfaces-config": {
      "interfaces": ["eth0"]
    },
    "lease-database": {
      "type": "memfile",
      "name": "/var/lib/kea/dhcp4.leases"
    },
    "subnet4": [{
      "subnet": "192.168.1.0/24",
      "pools": [{"pool": "192.168.1.100-192.168.1.200"}],
      "option-data": [
        {"name": "routers", "data": "192.168.1.1"},
        {"name": "domain-name-servers", "data": "192.168.1.1, 8.8.8.8"}
      ],
      "client-classes": [
        {
          "name": "BIOS",
          "test": "option[93].hex == 0x0000",
          "next-server": "192.168.1.10",
          "boot-file-name": "undionly.kpxe"
        },
        {
          "name": "UEFI",
          "test": "option[93].hex == 0x0007 or option[93].hex == 0x0009",
          "next-server": "192.168.1.10",
          "boot-file-name": "snponly.efi"
        },
        {
          "name": "iPXE",
          "test": "substring(option[77].hex,0,4) == 'iPXE'",
          "boot-file-name": "http://192.168.1.10/boot/menu.ipxe"
        }
      ]
    }]
  }
}
```

## nginx Configuration

### /etc/nginx/conf.d/certificator-boot.conf

```nginx
# =============================================================================
# CERTIFICATOR BOOT SERVER - nginx configuration
# =============================================================================

server {
    listen 80;
    server_name pxe.local 192.168.1.10;
    
    # Boot artifacts
    location /boot/ {
        alias /srv/certificator/http/boot/;
        autoindex on;
        
        # Large file support for squashfs
        sendfile on;
        tcp_nopush on;
        tcp_nodelay on;
        
        # Allow range requests (important for large squashfs)
        add_header Accept-Ranges bytes;
        
        # MIME types
        types {
            application/octet-stream sfs;
            application/octet-stream kpxe;
            application/octet-stream efi;
            text/plain ipxe;
        }
        
        # Cache control
        expires 1h;
        add_header Cache-Control "public, must-revalidate";
    }
    
    # Config endpoint (optional static config)
    location /config/ {
        alias /srv/certificator/http/config/;
        autoindex off;
        
        types {
            application/json json;
        }
    }
    
    # Health check
    location /health {
        return 200 "OK\n";
        add_header Content-Type text/plain;
    }
}
```

## iPXE Scripts

### /srv/certificator/http/boot/menu.ipxe

```bash
#!ipxe
# =============================================================================
# CERTIFICATOR MAIN BOOT MENU
# =============================================================================

# Variables (adjust to your server)
set server-ip 192.168.1.10
set boot-url http://${server-ip}/boot
set api-url https://${server-ip}:8443

# Default site ID (can be overridden via DHCP option)
set site-id SITE01

# Colors
set fg-pass 00ff00
set fg-fail ff0000
set fg-menu ffffff

# -----------------------------------------------------------------------------
# MAIN MENU
# -----------------------------------------------------------------------------
:menu
console --picture ${boot-url}/background.png --left 100 --right 100 --top 100
menu Certificator Hardware Testing Suite v1.0
item --gap --             ══════════════════════════════════════
item --key q quick        [Q] Quick Test (~5 min) - CPU, RAM, Storage basics
item --key f full         [F] Full Test (~30 min) - All tests, stress, surface scan
item --key d diag         [D] Diagnostics Only - No tests, inventory + manual tools
item --key o offline      [O] Offline Mode - No server upload, save to USB
item --gap --             ══════════════════════════════════════
item --key s shell        [S] Drop to iPXE shell
item --key r reboot       [R] Reboot
item --gap --             ══════════════════════════════════════
item --key a autoboot     Auto-boot Quick Test in ${countdown} seconds...
choose --timeout 30000 --default autoboot selected || goto menu
goto ${selected}

# -----------------------------------------------------------------------------
# QUICK TEST PROFILE
# -----------------------------------------------------------------------------
:quick
echo
echo ══════════════════════════════════════════════════════════════
echo   Starting Quick Test Profile
echo ══════════════════════════════════════════════════════════════
echo
set profile quick
set cert-offline false
goto boot

# -----------------------------------------------------------------------------
# FULL TEST PROFILE
# -----------------------------------------------------------------------------
:full
echo
echo ══════════════════════════════════════════════════════════════
echo   Starting Full Test Profile (this will take ~30 minutes)
echo ══════════════════════════════════════════════════════════════
echo
set profile full
set cert-offline false
goto boot

# -----------------------------------------------------------------------------
# DIAGNOSTICS ONLY
# -----------------------------------------------------------------------------
:diag
echo
echo ══════════════════════════════════════════════════════════════
echo   Starting Diagnostics Mode (inventory only, no tests)
echo ══════════════════════════════════════════════════════════════
echo
set profile diag
set cert-offline false
goto boot

# -----------------------------------------------------------------------------
# OFFLINE MODE
# -----------------------------------------------------------------------------
:offline
echo
echo ══════════════════════════════════════════════════════════════
echo   Starting Offline Mode
echo   Results will be saved to USB only - no server upload
echo ══════════════════════════════════════════════════════════════
echo
set profile quick
set cert-offline true
goto boot

# -----------------------------------------------------------------------------
# AUTO BOOT (same as quick)
# -----------------------------------------------------------------------------
:autoboot
goto quick

# -----------------------------------------------------------------------------
# BOOT SEQUENCE
# -----------------------------------------------------------------------------
:boot
echo
echo Loading kernel and initramfs...
echo   Server: ${server-ip}
echo   Profile: ${profile}
echo   Site: ${site-id}
echo   Offline: ${cert-offline}
echo

kernel ${boot-url}/vmlinuz initrd=initramfs.img \
    archisobasedir=boot \
    archiso_http_srv=http://${server-ip}/boot/ \
    ip=dhcp \
    cert_server=${api-url} \
    cert_site=${site-id} \
    cert_profile=${profile} \
    cert_offline=${cert-offline} \
    cow_spacesize=2G \
    copytoram=n \
    quiet

initrd ${boot-url}/initramfs.img

echo
echo Booting...
boot || goto failed

# -----------------------------------------------------------------------------
# FAILURE HANDLER
# -----------------------------------------------------------------------------
:failed
echo
echo ══════════════════════════════════════════════════════════════
echo   BOOT FAILED
echo ══════════════════════════════════════════════════════════════
echo
echo Press any key to return to menu...
prompt
goto menu

# -----------------------------------------------------------------------------
# iPXE SHELL
# -----------------------------------------------------------------------------
:shell
echo Type 'exit' to return to menu
shell
goto menu

# -----------------------------------------------------------------------------
# REBOOT
# -----------------------------------------------------------------------------
:reboot
reboot
```

### /srv/certificator/http/boot/profiles/quick.ipxe

```bash
#!ipxe
# Quick test profile - embedded in main menu, but can be fetched separately
set profile quick
set cert-offline false
chain ${boot-url}/menu.ipxe##boot
```

## Kernel Command Line Parameters

| Parameter | Required | Example | Description |
|-----------|----------|---------|-------------|
| `archiso_http_srv` | Yes | `http://192.168.1.10/boot/` | HTTP server for squashfs |
| `cert_server` | No | `https://192.168.1.10:8443` | Certificator API server |
| `cert_site` | No | `SITE01` | Site identifier for grouping |
| `cert_profile` | No | `quick` | Test profile to run |
| `cert_offline` | No | `true` | Disable upload, save to USB |
| `cert_operator` | No | `jsmith` | Operator ID for audit |
| `cert_upload_url` | No | `https://...` | Override upload endpoint |
| `cert_token` | No | `abc123...` | Upload auth token |
| `cert_key` | No | `base64...` | Signing key (encrypted) |
| `cert_autostart` | No | `true` | Auto-start tests on boot |
| `ip` | Yes | `dhcp` | Network config |
| `cow_spacesize` | No | `2G` | RAM overlay size |

## Building iPXE Binaries

### Compile from source with embedded script (optional)

```bash
# Clone iPXE
git clone https://github.com/ipxe/ipxe.git
cd ipxe/src

# Create embedded script that auto-chains to our menu
cat > embed.ipxe << 'EOF'
#!ipxe
dhcp
chain http://${next-server}/boot/menu.ipxe || shell
EOF

# Build BIOS version
make bin/undionly.kpxe EMBED=embed.ipxe

# Build UEFI version
make bin-x86_64-efi/snponly.efi EMBED=embed.ipxe

# Copy to TFTP root
cp bin/undionly.kpxe /srv/certificator/tftp/
cp bin-x86_64-efi/snponly.efi /srv/certificator/tftp/
```

### Pre-built binaries (simpler)

```bash
# Download from iPXE.org
wget http://boot.ipxe.org/undionly.kpxe -O /srv/certificator/tftp/undionly.kpxe
wget http://boot.ipxe.org/snponly.efi -O /srv/certificator/tftp/snponly.efi
```

## Firewall Rules (iptables)

```bash
#!/bin/bash
# Certificator PXE server firewall rules

# DHCP (UDP 67-68)
iptables -A INPUT -p udp --dport 67:68 -j ACCEPT

# TFTP (UDP 69 + dynamic ports)
iptables -A INPUT -p udp --dport 69 -j ACCEPT
iptables -A INPUT -p udp --dport 32768:60999 -j ACCEPT

# HTTP (TCP 80)
iptables -A INPUT -p tcp --dport 80 -j ACCEPT

# HTTPS for API (TCP 8443)
iptables -A INPUT -p tcp --dport 8443 -j ACCEPT

# Save rules
iptables-save > /etc/iptables/rules.v4
```

## Verification Checklist

### BIOS Boot Test
```bash
# 1. Set target machine to BIOS boot mode
# 2. Enable PXE/Network boot
# 3. Boot order: Network first
# 4. Expected: Should see iPXE banner, then menu
```

### UEFI Boot Test
```bash
# 1. Set target machine to UEFI boot mode
# 2. Disable Secure Boot (iPXE not signed)
# 3. Enable PXE/Network boot
# 4. Boot order: Network first
# 5. Expected: Should see iPXE banner, then menu
```

### Network Capture Debug
```bash
# Monitor DHCP traffic
tcpdump -i eth0 -n port 67 or port 68

# Monitor TFTP traffic
tcpdump -i eth0 -n port 69

# Monitor HTTP traffic
tcpdump -i eth0 -n port 80

# Check dnsmasq logs
tail -f /var/log/dnsmasq.log
```

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| No DHCP offer | dnsmasq not running, wrong interface | Check `systemctl status dnsmasq` |
| TFTP timeout | Firewall blocking UDP 69 | Open firewall |
| iPXE "No filename" | DHCP not configured for iPXE chainload | Check dhcp-userclass config |
| HTTP 404 | Wrong path in nginx or iPXE script | Verify paths match |
| Kernel panic | Squashfs not found or corrupt | Verify archiso_http_srv URL |
| Black screen after menu | Graphics mode issue | Add `nomodeset` to cmdline |

