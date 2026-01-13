FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY server/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy server application
COPY server/certificator_server/ ./certificator_server/

# Create non-root user
RUN useradd -m -s /bin/bash certificator && \
    mkdir -p /var/lib/certificator/{bundles,config/sites,config/profiles,keys,db} && \
    chown -R certificator:certificator /var/lib/certificator

USER certificator

EXPOSE 8443

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8443/health')" || exit 1

CMD ["uvicorn", "certificator_server.main:app", "--host", "0.0.0.0", "--port", "8443"]

