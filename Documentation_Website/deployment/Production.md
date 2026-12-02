---
website: true
title: Production Deployment
date: 2026-05-21
summary: Deploy with Coolify, configure webhooks, and set up SSL.
featured: true
priority: 2
tags:
  - deployment
---

> [!warning] Use gunicorn in production
> Never run `python3 app.py` in production. It starts Flask's development server which is single-threaded and not safe for public traffic. Always use gunicorn.

## Coolify (recommended)

[Coolify](https://coolify.io) is a self-hosted PaaS that handles Docker deployments, SSL, and reverse proxying.

The easiest setup uses the pre-built image from GHCR. Coolify pulls it directly without building anything on your server:

1. Add a new resource → **Docker Image**
2. Set image to `ghcr.io/airenare/inkstone:latest`
3. Set environment variables: `VAULT_REPO`, `SECRET_KEY`, `HIDE_ATTRIBUTION`, etc.
4. Set the exposed port to `8000`
5. Enable **Let's Encrypt** for automatic SSL
6. Under **Health Checks**, enable it with path `/healthz`, port `8000`, method `GET`, expected status `200`
7. Deploy

The container entrypoint clones your vault on first start and pulls it on subsequent starts. No build step, no source checkout needed.

> [!tip] Pinning to a version
> Use a commit SHA tag (e.g. `ghcr.io/airenare/inkstone:abc1234`) instead of `latest` if you want explicit control over which InkStone version runs. Available tags are listed on the [GHCR package page](https://github.com/airenare/inkstone/pkgs/container/inkstone).

### Keeping InkStone up to date

When a new InkStone version is released, a fresh image is pushed to GHCR automatically. To pick it up:

- Manual: click Redeploy in Coolify. Since the image is already built, it takes a few seconds.
- Scheduled: in your Coolify app, enable **Scheduled Deployments** and set a cron expression (e.g. `0 3 * * *` for nightly at 3 AM). Coolify will pull `:latest` and redeploy on that schedule.

There's no mechanism for instant push-triggered updates to third-party deployments. It would require adding a secret to the InkStone repo itself, which only the maintainer can do. Scheduled redeployment is the practical alternative.

### Health check

InkStone exposes `/healthz`. It returns `200` with `{"status": "ok", "version": "…", "pages": N}` once the vault has loaded, and `503` with `{"status": "starting"}` before that. It is unauthenticated, never cached, and reveals only the version and page count.

The Docker image also ships a built-in `HEALTHCHECK` that polls this endpoint every 30 seconds (60-second start period, to leave time for the vault clone). Coolify's own health check, configured as above, takes precedence when enabled. Coolify runs its check inside the container with `wget`, so both `curl` and `wget` are installed in the image. Double-check the path is spelled `/healthz`. With either one on, Coolify waits for a healthy container before switching traffic, so a broken deploy never replaces a working one.

### Auto-deploy from GitHub Actions behind Cloudflare

If your Coolify dashboard sits behind Cloudflare's proxy, check these when the deploy step fails:

- **HTTP 403 with a "Just a moment..." page:** Cloudflare is challenging GitHub's runner IPs. On the free plan, Bot Fight Mode cannot be bypassed by a custom rule. Turn it off for the zone and add a custom rule that issues a **Managed Challenge** for your Coolify hostname, excluding `/api/v1/deploy` and `/webhooks/`, so the dashboard stays protected. Alternatives: call Coolify over SSH on `localhost`, or use Coolify's scheduled redeployments.
- **HTTP 405 "changed to a POST request":** Coolify 4.7+ needs `POST` for `/api/v1/deploy`. The workflow already uses it.
- **HTTP 401/403 from Coolify itself:** the API token is missing or lacks the deploy permission.

Test from a real workflow run. Requests from your own machine are usually not challenged, so a local `curl` proves nothing.

## Webhook for live updates

To update the site content without redeploying:

1. Set `WEBHOOK_SECRET` in your environment:
   ```bash
   WEBHOOK_SECRET=a-random-secret-string
   ```
2. Add a GitHub webhook on your vault repository:
   - **Payload URL**: `https://yourdomain.com/webhook`
   - **Content type**: `application/json`
   - **Secret**: same value as `WEBHOOK_SECRET`
   - **Events**: Just the push event

On every push to the vault repo, GitHub sends a POST to `/webhook`. InkStone validates the signature with `WEBHOOK_SECRET`, then pulls the latest vault content and reloads. No container restart needed.

## Subpath hosting

If InkStone is hosted at a path prefix rather than the root (e.g. `https://example.com/inkstone/`):

```bash
URL_PATH_PREFIX=/inkstone
```

All generated attachment URLs, nav links, and feeds will include the prefix.

## SSL

InkStone itself is HTTP only. SSL termination should be handled by a reverse proxy:

- Coolify: built-in Let's Encrypt
- Caddy: automatic HTTPS with a `Caddyfile`
- Nginx: proxy pass to `localhost:8000` with Certbot

## SECRET_KEY

Set a long random string to persist visitor sessions (theme preference, unlocked private notes) across restarts:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Without it, every server restart invalidates all sessions.
