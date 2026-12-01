# InkStone — Backlog

*Completed items live in [DONE.md](DONE.md).*

---

## P2 — Lower Priority

- [ ] **[Tasks] Limit `tasks` queries to published notes** — `tasks.py` currently searches every vault note, including private ones (no `website: true`), so a query such as `path includes Tasks/` on a public page publishes tasks from private notes. Fix: skip index entries whose frontmatter lacks `website: true` (optionally add an opt-in like `include private` per query).
- [ ] **[Frontend] Migrate theme colors to `light-dark()` tokens** — replace the duplicated `[data-theme="light"]` / dark blocks in `base.css` and the seven `theme-*.css` files with `light-dark()` custom properties, and have the theme toggle set `color-scheme` instead of toggling per-selector overrides. Large, visual-regression-prone refactor: needs its own spec and plan, and a screenshot comparison of every theme in light and dark. See `docs/superpowers/specs/2026-11-13-modern-web-review.md`.
- [ ] **[Business][Analytics] Discover live InkStone sites** — two approaches:
  1. **Passive:** Search for `"built with InkStone"` attribution footer (e.g. via PublicWWW or Google); check GitHub fork count.
  2. **Active:** Add opt-out telemetry ping on server boot (version + Python version only, no PII); disclose in README; honor `INKSTONE_TELEMETRY=0` env var.

- [ ] **[Business][Domain] Register production domain** — secure `inkstone.dev` or a close alternative.
- [ ] **[Business][Hosting] Choose and set up production hosting** — evaluate and deploy in this order:
  1. **Fly.io** — Docker-native, fast path from repo root.
  2. **Render** — GitHub auto-deploy, easy setup.
  3. **Railway** — minimal config with `gunicorn`. (!)
  4. **Hetzner VPS** — lowest recurring cost, manual infra.
  5. **DigitalOcean App Platform** — managed deployment from GitHub.
