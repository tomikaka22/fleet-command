# syntax=docker/dockerfile:1
FROM docker.io/library/python:3.12-alpine

LABEL org.opencontainers.image.title="Pocket Fleet Private Server Emulator" \
      org.opencontainers.image.description="Zero-dependency Python 3 server emulator, AI fleet engine, and Material You Admin WebUI for Pocket Fleet 1.5.7" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.licenses="AGPL-3.0-only"

WORKDIR /app

COPY server/balance.py \
     server/game_data.py \
     server/ai_fleet.py \
     server/server_manager.py \
     server/admin_ui.py \
     server/pf_server.py ./

RUN mkdir -p /data && chown -R 1000:1000 /app /data

USER 1000:1000

ENV PF_BIND_HOST=0.0.0.0 \
    PF_HTTP_PORT=8480 \
    PF_GAME_PORT=8485 \
    PF_ARCHIVAL_GAME_PORT=8486 \
    PF_ARCHIVAL_RI_DELAY_MS=35 \
    PF_DATA_DIR=/data \
    PF_UNLOCK_EXPANSIONS=1 \
    PF_STARTING_KP=0 \
    PF_AUTO_REGISTER=0 \
    PF_LOG_LEVEL=INFO

VOLUME ["/data"]

# 8480: HTTP API, Lobby XML & Admin WebUI
# 8485-8490: Primary Custom Balance, 2012 Classic, and additional WebUI-managed TCP match servers
EXPOSE 8480/tcp 8485/tcp 8486/tcp 8487/tcp 8488/tcp 8489/tcp 8490/tcp

STOPSIGNAL SIGTERM

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PF_HTTP_PORT\", \"8480\")}/health', timeout=3)" || exit 1

CMD ["python3", "-u", "/app/pf_server.py"]
