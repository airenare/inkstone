FROM python:3.11-slim

# git: clone/pull the vault at runtime; curl + wget: healthchecks
# (Docker HEALTHCHECK uses curl; Coolify's own check uses wget)
RUN apt-get update && apt-get install -y --no-install-recommends git curl wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir -r requirements.txt
RUN chmod +x /app/entrypoint.sh

# VAULT_PATH=/vault is the production default.
# config.py falls back to ./Documentation_Website if /vault does not exist.
ENV VAULT_PATH=/vault

EXPOSE 8000

# /healthz returns 200 once the vault is loaded (503 while starting).
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/healthz || exit 1
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn", "-w", "5", "-b", "0.0.0.0:8000", "app:app"]
