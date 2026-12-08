FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       apt-transport-https ca-certificates curl debian-archive-keyring \
       debian-keyring gnupg supervisor unzip \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' \
       | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' \
       -o /etc/apt/sources.list.d/caddy-stable.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends caddy \
    && rm -rf /var/lib/apt/lists/*

# The official Xray release archive is resolved at build time; Railway's default
# Linux deployment architecture is amd64.
RUN set -eux; \
    mkdir -p /tmp/xray; \
    curl -fsSL --retry 3 \
      'https://github.com/XTLS/Xray-core/releases/latest/download/Xray-linux-64.zip' \
      -o /tmp/xray-release.zip; \
    unzip -q /tmp/xray-release.zip -d /tmp/xray; \
    install -m 0755 /tmp/xray/xray /usr/local/bin/xray; \
    rm -rf /tmp/xray /tmp/xray-release.zip

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py runtime.py render_xray_config.py start.sh ./
COPY Caddyfile /etc/caddy/Caddyfile
COPY supervisord.conf /etc/supervisor/supervisord.conf
RUN chmod 0755 /app/start.sh

EXPOSE 8080
CMD ["/app/start.sh"]
