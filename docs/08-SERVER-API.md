# Central Server API

## Server Overview

The central server provides:
1. Bundle upload and storage
2. Configuration distribution
3. Signature verification
4. Web UI for searching and viewing certificates

## API Endpoints

### Base URL
```
https://certificator.local:8443/api/v1
```

### Authentication

All upload endpoints require a Bearer token:
```
Authorization: Bearer <upload_token>
```

### Endpoints Summary

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/upload` | Yes | Upload certificate bundle |
| GET | `/config/{site_id}` | No* | Get site configuration |
| GET | `/profiles` | No | List available test profiles |
| GET | `/certificates` | No | Search certificates |
| GET | `/certificates/{id}` | No | Get certificate details |
| GET | `/certificates/{id}/download` | No | Download bundle ZIP |
| GET | `/certificates/{id}/pdf` | No | Download PDF only |
| POST | `/verify` | No | Verify a bundle |
| GET | `/health` | No | Health check |

*Config may optionally require auth

---

## POST /upload

Upload a certificate bundle.

### Request
```http
POST /api/v1/upload HTTP/1.1
Host: certificator.local:8443
Authorization: Bearer eyJhbGc...
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="bundle"; filename="2026-01-12-SITE01-ABC123456-quick-PASS.zip"
Content-Type: application/zip

<binary data>
------WebKitFormBoundary--
```

### Response - Success
```json
{
  "status": "success",
  "message": "Bundle uploaded successfully",
  "certificate_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "2026-01-12-SITE01-ABC123456-quick-PASS.zip",
  "verification": {
    "signature_valid": true,
    "files_valid": true,
    "schema_valid": true
  }
}
```

### Response - Error
```json
{
  "status": "error",
  "message": "Signature verification failed",
  "detail": "Unknown signing key: SITE02-KEY-2025"
}
```

### Status Codes
- `201 Created` - Bundle uploaded successfully
- `400 Bad Request` - Invalid bundle format
- `401 Unauthorized` - Missing or invalid token
- `409 Conflict` - Bundle already exists
- `422 Unprocessable Entity` - Signature verification failed

---

## GET /config/{site_id}

Get configuration for a specific site.

### Request
```http
GET /api/v1/config/SITE01 HTTP/1.1
Host: certificator.local:8443
```

### Response
```json
{
  "site": {
    "site_id": "SITE01",
    "site_name": "Main Warehouse",
    "organization": "Acme Corp",
    "contact_email": "it@acme.com"
  },
  "server": {
    "api_url": "https://certificator.local:8443",
    "upload_url": "https://certificator.local:8443/api/v1/upload"
  },
  "signing": {
    "key_id": "SITE01-KEY-2026",
    "public_key": "MCowBQYDK2VwAyEA..."
  },
  "upload": {
    "enabled": true,
    "method": "https",
    "retry_count": 3
  },
  "profiles": {
    "quick": {
      "profile_id": "quick",
      "profile_name": "Quick Test",
      "estimated_duration_minutes": 5,
      "tests": [...]
    },
    "full": {
      "profile_id": "full",
      "profile_name": "Full Test",
      "estimated_duration_minutes": 30,
      "tests": [...]
    }
  },
  "default_profile": "quick"
}
```

---

## GET /profiles

List available test profiles.

### Request
```http
GET /api/v1/profiles HTTP/1.1
Host: certificator.local:8443
```

### Response
```json
{
  "profiles": [
    {
      "profile_id": "quick",
      "profile_name": "Quick Test",
      "description": "Fast hardware verification (~5 minutes)",
      "estimated_duration_minutes": 5,
      "test_count": 9
    },
    {
      "profile_id": "full",
      "profile_name": "Full Test",
      "description": "Comprehensive testing (~30 minutes)",
      "estimated_duration_minutes": 30,
      "test_count": 21
    },
    {
      "profile_id": "diag",
      "profile_name": "Diagnostics Only",
      "description": "Inventory collection, no stress tests",
      "estimated_duration_minutes": 2,
      "test_count": 9
    }
  ]
}
```

---

## GET /certificates

Search and list certificates.

### Query Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `serial` | string | Filter by serial number (partial match) |
| `uuid` | string | Filter by system UUID |
| `site_id` | string | Filter by site |
| `status` | string | Filter by status (PASS/FAIL/WARN) |
| `date_from` | date | Filter by date range start |
| `date_to` | date | Filter by date range end |
| `profile` | string | Filter by test profile |
| `page` | int | Page number (default: 1) |
| `per_page` | int | Results per page (default: 50, max: 100) |

### Request
```http
GET /api/v1/certificates?site_id=SITE01&status=PASS&date_from=2026-01-01&per_page=20 HTTP/1.1
Host: certificator.local:8443
```

### Response
```json
{
  "total": 156,
  "page": 1,
  "per_page": 20,
  "pages": 8,
  "certificates": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "filename": "2026-01-12-SITE01-ABC123456-quick-PASS.zip",
      "site_id": "SITE01",
      "serial_number": "ABC123456",
      "uuid": "4C4C4544-0044-3610-8046-B4C04F564D31",
      "profile_id": "quick",
      "overall_status": "PASS",
      "generated_at": "2026-01-12T14:30:00Z",
      "uploaded_at": "2026-01-12T14:31:05Z",
      "system_info": {
        "manufacturer": "Dell Inc.",
        "product_name": "OptiPlex 7090"
      },
      "test_summary": {
        "total": 9,
        "passed": 9,
        "failed": 0,
        "warnings": 0
      }
    }
  ]
}
```

---

## GET /certificates/{id}

Get detailed certificate information.

### Request
```http
GET /api/v1/certificates/550e8400-e29b-41d4-a716-446655440000 HTTP/1.1
Host: certificator.local:8443
```

### Response
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "2026-01-12-SITE01-ABC123456-quick-PASS.zip",
  "manifest": { ... },
  "inventory": { ... },
  "test_results": [ ... ],
  "signature": {
    "valid": true,
    "key_id": "SITE01-KEY-2026",
    "signed_at": "2026-01-12T14:30:00Z"
  },
  "download_urls": {
    "bundle": "/api/v1/certificates/550e8400.../download",
    "pdf": "/api/v1/certificates/550e8400.../pdf"
  }
}
```

---

## POST /verify

Verify a certificate bundle.

### Request (File Upload)
```http
POST /api/v1/verify HTTP/1.1
Host: certificator.local:8443
Content-Type: multipart/form-data; boundary=----Boundary

------Boundary
Content-Disposition: form-data; name="bundle"; filename="certificate.zip"
Content-Type: application/zip

<binary data>
------Boundary--
```

### Request (ID Lookup)
```http
POST /api/v1/verify HTTP/1.1
Host: certificator.local:8443
Content-Type: application/json

{
  "certificate_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Response
```json
{
  "valid": true,
  "verification_time": "2026-01-12T15:00:00Z",
  "signature": {
    "valid": true,
    "algorithm": "Ed25519",
    "key_id": "SITE01-KEY-2026",
    "key_trusted": true,
    "signed_at": "2026-01-12T14:30:00Z"
  },
  "files": {
    "valid": true,
    "total": 12,
    "verified": 12
  },
  "schema": {
    "valid": true,
    "version": "1.0.0"
  },
  "certificate": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "site_id": "SITE01",
    "serial_number": "ABC123456",
    "overall_status": "PASS",
    "generated_at": "2026-01-12T14:30:00Z"
  }
}
```

---

## Database Schema

### PostgreSQL Schema

```sql
-- Sites
CREATE TABLE sites (
    site_id VARCHAR(64) PRIMARY KEY,
    site_name VARCHAR(255) NOT NULL,
    organization VARCHAR(255),
    contact_email VARCHAR(255),
    config JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Signing Keys
CREATE TABLE signing_keys (
    key_id VARCHAR(128) PRIMARY KEY,
    site_id VARCHAR(64) REFERENCES sites(site_id),
    public_key BYTEA NOT NULL,
    algorithm VARCHAR(32) DEFAULT 'Ed25519',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    revocation_reason TEXT,
    is_active BOOLEAN DEFAULT TRUE
);

-- Upload Tokens
CREATE TABLE upload_tokens (
    token_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token_hash VARCHAR(128) NOT NULL UNIQUE,  -- SHA256 of token
    site_id VARCHAR(64) REFERENCES sites(site_id),
    description VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    last_used_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE
);

-- Certificates
CREATE TABLE certificates (
    id UUID PRIMARY KEY,
    filename VARCHAR(512) NOT NULL UNIQUE,
    site_id VARCHAR(64) REFERENCES sites(site_id),
    serial_number VARCHAR(128),
    system_uuid VARCHAR(64),
    asset_tag VARCHAR(128),
    profile_id VARCHAR(64),
    overall_status VARCHAR(16) NOT NULL,
    
    -- Denormalized for search
    manufacturer VARCHAR(255),
    product_name VARCHAR(255),
    cpu_model VARCHAR(255),
    total_ram_bytes BIGINT,
    
    -- Test summary
    tests_total INTEGER,
    tests_passed INTEGER,
    tests_failed INTEGER,
    tests_warnings INTEGER,
    
    -- Timestamps
    test_started_at TIMESTAMPTZ,
    test_ended_at TIMESTAMPTZ,
    generated_at TIMESTAMPTZ NOT NULL,
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Signing
    signing_key_id VARCHAR(128) REFERENCES signing_keys(key_id),
    signature_valid BOOLEAN,
    
    -- Storage
    storage_path VARCHAR(1024) NOT NULL,
    file_size_bytes BIGINT,
    
    -- Full data
    manifest JSONB,
    inventory JSONB
);

-- Indexes
CREATE INDEX idx_certificates_serial ON certificates(serial_number);
CREATE INDEX idx_certificates_uuid ON certificates(system_uuid);
CREATE INDEX idx_certificates_site ON certificates(site_id);
CREATE INDEX idx_certificates_status ON certificates(overall_status);
CREATE INDEX idx_certificates_generated ON certificates(generated_at);
CREATE INDEX idx_certificates_manufacturer ON certificates(manufacturer);

-- Full text search
CREATE INDEX idx_certificates_search ON certificates USING gin(
    to_tsvector('english', 
        coalesce(serial_number, '') || ' ' ||
        coalesce(system_uuid, '') || ' ' ||
        coalesce(manufacturer, '') || ' ' ||
        coalesce(product_name, '') || ' ' ||
        coalesce(asset_tag, '')
    )
);

-- Test Profiles (optional, can be in JSON config)
CREATE TABLE test_profiles (
    profile_id VARCHAR(64) PRIMARY KEY,
    profile_name VARCHAR(255) NOT NULL,
    description TEXT,
    estimated_duration_minutes INTEGER,
    config JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);
```

### SQLite Schema (MVP)

```sql
-- Simplified schema for MVP
CREATE TABLE certificates (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL UNIQUE,
    site_id TEXT,
    serial_number TEXT,
    system_uuid TEXT,
    profile_id TEXT,
    overall_status TEXT NOT NULL,
    manufacturer TEXT,
    product_name TEXT,
    tests_total INTEGER,
    tests_passed INTEGER,
    generated_at TEXT NOT NULL,
    uploaded_at TEXT DEFAULT (datetime('now')),
    storage_path TEXT NOT NULL,
    manifest TEXT,  -- JSON
    inventory TEXT  -- JSON
);

CREATE INDEX idx_serial ON certificates(serial_number);
CREATE INDEX idx_site ON certificates(site_id);
CREATE INDEX idx_status ON certificates(overall_status);
CREATE INDEX idx_generated ON certificates(generated_at);

CREATE TABLE upload_tokens (
    token_hash TEXT PRIMARY KEY,
    site_id TEXT,
    description TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    is_active INTEGER DEFAULT 1
);
```

---

## Storage Layout

```
/var/lib/certificator/
├── bundles/
│   └── 2026/
│       └── 01/
│           └── 12/
│               ├── 2026-01-12-SITE01-ABC123456-quick-PASS.zip
│               ├── 2026-01-12-SITE01-DEF789012-full-FAIL.zip
│               └── ...
├── config/
│   ├── sites/
│   │   ├── SITE01.json
│   │   └── SITE02.json
│   └── profiles/
│       ├── quick.json
│       ├── full.json
│       └── diag.json
├── keys/
│   ├── SITE01-KEY-2026.pub
│   └── SITE02-KEY-2026.pub
└── db/
    └── certificator.db  # SQLite database
```

---

## Server Implementation

### FastAPI Application Structure

```python
# server/certificator_server/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .api import router as api_router
from .web import router as web_router
from .db.session import init_db
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


app = FastAPI(
    title="Certificator Server",
    description="Hardware certification management server",
    version="1.0.0",
    lifespan=lifespan
)

# API routes
app.include_router(api_router, prefix="/api/v1")

# Web UI routes
app.include_router(web_router)

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")
```

### Upload Endpoint Implementation

```python
# server/certificator_server/api/upload.py
import hashlib
import zipfile
from pathlib import Path
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..db.models import Certificate, UploadToken
from ..config import settings
from ..verify import verify_bundle_stream


router = APIRouter()


async def verify_upload_token(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db)
) -> UploadToken:
    """Verify the upload authorization token."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization[7:]
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    
    result = await db.execute(
        select(UploadToken).where(
            UploadToken.token_hash == token_hash,
            UploadToken.is_active == True
        )
    )
    upload_token = result.scalar_one_or_none()
    
    if not upload_token:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    # Update last used
    upload_token.last_used_at = datetime.utcnow()
    await db.commit()
    
    return upload_token


@router.post("/upload")
async def upload_bundle(
    bundle: UploadFile = File(...),
    token: UploadToken = Depends(verify_upload_token),
    db: AsyncSession = Depends(get_db)
):
    """Upload a certificate bundle."""
    
    # Read bundle into memory
    content = await bundle.read()
    
    # Verify bundle
    verification = await verify_bundle_stream(content)
    if not verification["valid"]:
        raise HTTPException(
            status_code=422,
            detail=verification["message"]
        )
    
    # Extract manifest
    with zipfile.ZipFile(BytesIO(content)) as zf:
        manifest = json.loads(zf.read("manifest.json"))
        inventory = json.loads(zf.read("inventory.json"))
    
    # Check for duplicate
    existing = await db.execute(
        select(Certificate).where(Certificate.id == manifest["manifest_id"])
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Bundle already exists")
    
    # Determine storage path
    generated = datetime.fromisoformat(manifest["generated_at"].replace("Z", "+00:00"))
    storage_dir = Path(settings.bundle_storage_path) / generated.strftime("%Y/%m/%d")
    storage_dir.mkdir(parents=True, exist_ok=True)
    
    filename = bundle.filename or f"{manifest['manifest_id']}.zip"
    storage_path = storage_dir / filename
    
    # Write bundle
    storage_path.write_bytes(content)
    
    # Create database record
    machine_id = manifest.get("machine_id", {})
    system_info = inventory.get("system", {})
    
    cert = Certificate(
        id=UUID(manifest["manifest_id"]),
        filename=filename,
        site_id=manifest.get("site_id"),
        serial_number=machine_id.get("serial_number"),
        system_uuid=machine_id.get("uuid"),
        profile_id=manifest.get("profile_id"),
        overall_status=manifest["overall_status"],
        manufacturer=system_info.get("manufacturer"),
        product_name=system_info.get("product_name"),
        tests_total=len(manifest.get("tests", [])),
        tests_passed=sum(1 for t in manifest.get("tests", []) if t["status"] == "PASS"),
        generated_at=generated,
        storage_path=str(storage_path),
        file_size_bytes=len(content),
        manifest=manifest,
        inventory=inventory
    )
    
    db.add(cert)
    await db.commit()
    
    return {
        "status": "success",
        "message": "Bundle uploaded successfully",
        "certificate_id": str(cert.id),
        "filename": filename,
        "verification": verification
    }
```

---

## Docker Deployment

### docker-compose.yml

```yaml
version: '3.8'

services:
  server:
    build:
      context: ./server
      dockerfile: Dockerfile
    ports:
      - "8443:8443"
    volumes:
      - bundle_data:/var/lib/certificator/bundles
      - ./config:/etc/certificator:ro
    environment:
      - DATABASE_URL=postgresql://cert:password@db:5432/certificator
      - BUNDLE_STORAGE_PATH=/var/lib/certificator/bundles
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    volumes:
      - db_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_USER=cert
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=certificator
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
      - boot_artifacts:/srv/boot:ro
    depends_on:
      - server
    restart: unless-stopped

volumes:
  bundle_data:
  db_data:
  boot_artifacts:
```

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY certificator_server/ ./certificator_server/
COPY static/ ./static/
COPY templates/ ./templates/

# Create non-root user
RUN useradd -m -s /bin/bash appuser && \
    mkdir -p /var/lib/certificator && \
    chown -R appuser:appuser /var/lib/certificator

USER appuser

EXPOSE 8443

CMD ["uvicorn", "certificator_server.main:app", "--host", "0.0.0.0", "--port", "8443"]
```

