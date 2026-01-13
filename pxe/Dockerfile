FROM alpine:latest

# Install dnsmasq, nginx, and utilities
RUN apk add --no-cache \
    dnsmasq \
    nginx \
    curl \
    wget \
    bash

# Create directories
RUN mkdir -p /srv/certificator/{tftp,http/boot,http/config} && \
    mkdir -p /var/lib/dnsmasq && \
    mkdir -p /var/log

# Download iPXE binaries (if not provided via volume)
RUN wget -q -O /srv/certificator/tftp/undionly.kpxe \
    http://boot.ipxe.org/undionly.kpxe || echo "Download failed, will use volume" && \
    wget -q -O /srv/certificator/tftp/snponly.efi \
    http://boot.ipxe.org/snponly.efi || echo "Download failed, will use volume"

# Copy configuration files (will be overridden by volumes if needed)
COPY pxe/dnsmasq/certificator.conf /etc/dnsmasq.d/certificator.conf
COPY pxe/nginx/certificator-boot.conf /etc/nginx/http.d/certificator-boot.conf
COPY pxe/ipxe/menu.ipxe /srv/certificator/http/boot/menu.ipxe

# Create startup script
RUN echo '#!/bin/bash' > /start.sh && \
    echo 'set -e' >> /start.sh && \
    echo '' >> /start.sh && \
    echo '# Start nginx in background' >> /start.sh && \
    echo 'nginx' >> /start.sh && \
    echo '' >> /start.sh && \
    echo '# Start dnsmasq in foreground (with logging)' >> /start.sh && \
    echo 'dnsmasq --no-daemon --log-queries --log-dhcp --log-facility=-' >> /start.sh && \
    chmod +x /start.sh

# Expose ports
# UDP 67 = DHCP
# UDP 69 = TFTP
# TCP 80 = HTTP
EXPOSE 67/udp 69/udp 80

# Health check (check if processes are running)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD pgrep -f "dnsmasq|nginx" || exit 1

CMD ["/start.sh"]

