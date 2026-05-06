# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

Certificator is a PXE-bootable hardware testing and certification platform. It has two main Python components for development:

- **Server** (`server/`): FastAPI REST API — receives, stores, searches, and verifies certificate bundles. Uses SQLite by default (no external DB needed).
- **App** (`app/`): Python CLI/TUI client — collects hardware inventory, runs tests, generates signed certificate bundles.

The PXE boot server (`pxe/`) and ISO builder (`iso/`) are infrastructure-only and not needed for typical development.

### Virtual environments

Each component has its own virtualenv at `<component>/venv/`. Activate before running:

```bash
# Server
cd server && source venv/bin/activate

# App
cd app && source venv/bin/activate
```

### Running the server

```bash
cd server && source venv/bin/activate
uvicorn certificator_server.main:app --host 0.0.0.0 --port 8443
```

Health check: `curl http://localhost:8443/health`
Swagger docs: `http://localhost:8443/docs`

### Running the app CLI

```bash
cd app && source venv/bin/activate
certificator --help
certificator --inventory          # Collect hardware inventory as JSON
certificator --version            # Show version
```

### Linting

Both components use `ruff`. The app component has ruff config in `pyproject.toml`. The server does not have ruff config — use defaults.

```bash
# App
cd app && source venv/bin/activate && ruff check .

# Server
cd server && source venv/bin/activate && ruff check .
```

### Testing

No automated test files exist yet (alpha project). pytest is configured in `app/pyproject.toml` with `testpaths = ["tests"]` but the directory is empty. Run `pytest` from the `app/` directory when tests are added.

### Gotchas

- `python3.12-venv` system package is required to create virtualenvs (installed via update script).
- The server has a pre-existing unused import lint error (`StaticFiles` in `main.py`) — do not fix unless specifically asked.
- The app has many pre-existing ruff warnings (whitespace issues) — these are cosmetic.
- The `Makefile` targets `install-app` and `install-server-app` use `source` which doesn't work with make's default `/bin/sh`. Use the manual venv commands above instead.
