# InkStone
> Your notes, published.


<img src="frontend/static/InkStoneLogo/InkStoneLogo.png" 
  alt="InkStoneLogo" 
  width="200" 
  align="left" 
  style="margin-right: 15px;">




A lightweight Python/Flask server that 

turns an **Obsidian vault into a website**. 

Write in Obsidian, push to GitHub, see it live. 

No export step, no build pipeline, no CMS.

<br clear="left" />


---

## How it works

Your vault's folder structure maps directly to URL paths:

| Vault path | URL |
|---|---|
| `blog/My Post.md` | `/blog/my-post` |
| `gallery/Neon Dreams.md` | `/gallery/neon-dreams` |
| `books/Anathem.md` | `/books/anathem` |

A note with `type: homepage` in its frontmatter serves its content at the section root (`/`, `/blog`, `/gallery`). A note with `type: listing` renders an auto-generated post index at the section root instead.

Notes placed in the **vault root** (no subfolder) are served at `/slug` with no section prefix. They don't appear in any auto-generated listing — ideal for standalone pages like About, Contact, or Uses. Link to them via `[[wiki-links]]` from your content, or pin them to the top nav with `menu_order` in frontmatter.

---

## Features

### Obsidian-native syntax

- **Callouts** — `> [!tip]` boxes; all standard Obsidian types; collapsible (`> [!type]-`) or pinned open (`> [!type]+`); rendered as native `<details>`
- **Wiki-links** — `[[Note]]`, `[[Note|alias]]`, `[[Note#Heading]]`, `[[Note^block-id]]` — resolved across all vault sections even when filename, title, and slug differ. Path-prefixed links that Obsidian generates (e.g. `[[blog/My Post__website.canvas|My Post__website]]`) auto-resolve to the correct URL with the path prefix, extension, and `__website` marker stripped from both the URL and display text
- **Image embeds** — `![[file.jpg]]` on its own line becomes a lightbox-enabled image; multiple on one line become a slider; `![[photo.jpg|Caption]]` renders a `<figcaption>`; `![[photo.jpg|inline]]` renders a plain centered illustration without a lightbox (combine: `|inline 300` for width, `|inline Caption` for caption, `|inline 300 Caption` for both); `![[photo.jpg|left]]` / `![[photo.jpg|right]]` floats the image so text wraps beside it — the float clears automatically at any heading or end of article, use `---` to clear mid-paragraph
- **Note transclusion** — `![[Note Title]]` or `![[Note Title#Heading]]` embeds another note (or just one section) inline
- **Audio embeds** — `![[file.mp3]]` → `<audio>` element; `.mp3`, `.ogg`, `.wav`, `.flac`, `.m4a` supported
- **Checkboxes** — `- [ ]` / `- [x]` → HTML checkbox lists with proper nesting
- **Highlights** — `==text==` → `<mark>` tags
- **Footnotes** — `[^1]` / `[^note]` syntax with backlinks
- **Block references** — `^block-id` on a paragraph creates an anchor target; `[[Note^id]]` links scroll to it
- **Aliases** — `aliases:` frontmatter registers alternate wiki-link names that resolve to the same post

### Math & diagrams

- **Mermaid** — fenced ` ```mermaid ``` ` blocks rendered client-side via Mermaid.js; adapts to dark and light theme automatically
- **LaTeX / KaTeX** — `$inline$` and `$$block$$`; expressions protected from the markdown parser before rendering; escape a literal dollar with `\$`

### Tasks

- **Tasks queries** — ` ```tasks ``` ` blocks (Obsidian Tasks plugin) run server-side over every vault note's `- [ ]` items: `not done`/`done`, `due today|tomorrow|before|after|on <date>|this <weekday>|this week`, `no due date`, `tags include`, `path includes`, `description includes`, `priority is`, `sort by`, `limit`, `hide due date`; empty results render "0 tasks". Relative dates are re-evaluated automatically: the vault re-renders on the first request after midnight when any page uses them. Set `TIMEZONE` (IANA name, e.g. `America/Los_Angeles`) to control when the day rolls over; defaults to the server's timezone.

### Dataview

- **Table and list queries** — `TABLE` and `LIST` queries in fenced ` ```dataview ``` ` blocks executed server-side; supports `FROM`, `WHERE`, `SORT`, `LIMIT`, `GROUP BY` with per-group headings; `TABLE` auto-prepends a File column matching Obsidian's output; `LIST expr` renders `Link: value`, matching Obsidian; `FROM` supports `"folder1" OR "folder2"` and `AND` for multi-folder filtering
- **Inline queries** — `` `= this.field` `` or `` `$= this.field` `` expressions in prose evaluated against the current note's frontmatter; `dv.pages("#tag").length` for vault-wide counts
- **Obsidian Bases** — publish with `website: true` or filename marker `Title__website.base`; feature on listings with `featured: true` or filename marker `__featured`; views render as filtered, sorted HTML tables with live data. Embed any base view inline in a note with `![[BaseName.base]]`

### Canvas

- **Visual boards** — publish a `.canvas` file by naming it `Your Title__website.canvas` (title is the part before `__website`; Obsidian won't strip this) or by legacy `"website": true` in the JSON. Interactive diagrams: pan by dragging, zoom with the scroll wheel (zoom-to-cursor), pinch-to-zoom on touch, fit-to-view button (⊡), and a wide-view button (⛶) that expands the canvas to nearly fill the browser window (press Esc to exit). Text nodes render the full markdown pipeline (callouts, tables, wiki-links, Dataview, etc.). File, link, and group node types supported; edges as directed SVG bezier curves with `fromEnd`/`toEnd` directionality per the jsoncanvas spec; file nodes link to published posts and embed a scrollable preview of the note body when the file resolves; file nodes that point at vault image/audio/video paths render that media in the card; link nodes show the domain and a ↗ icon; group nodes get a color tint; edge labels as HTML overlays; node borders follow Obsidian's 6 preset colors. If the site lives under a URL prefix (e.g. `/inkstone`), set `URL_PATH_PREFIX` in `.env` so `![[embeds]]` and canvas media use the correct `/inkstone/attachments/…` URLs.
- **Inline canvas embeds** — use `![[CanvasName]]` or `![[CanvasName.canvas]]` anywhere in a note body to render that canvas as an interactive inline block (400 px tall, scrollable, full wide-mode support). Path-prefixed links that Obsidian generates (e.g. `![[blog/My Board__website.canvas]]`) resolve correctly. Unresolved names are left for transclusion.

### Content embeds

- **Feed block** — embed a stream of recent posts from any section inline, anywhere in a note (including the homepage):
  ````
  ```feed 5 /blog
  ```
  ````
  Shows the 5 most recent posts as excerpt cards with title, date, reading time, and a "Read more" link. The section path is optional; omitting it defaults to the current page's section.

- **Note block** — embed a single specific post by URL path:
  ````
  ```note /blog/my-post
  ```
  ````
  Renders as an excerpt card. Add `full` for the complete post body; add `nodate` to suppress the date and reading time (useful when embedding a note as a plain content panel):
  ````
  ```note /blog/my-post full nodate
  ```
  ````
  Flags are optional and order-independent. Both `feed` and `note` blocks work on any page type, including homepages and listing pages.

- **Excerpt cut point** — authors mark where the preview ends with `<!-- more -->` in the post body. Everything before it appears in feed/note previews; everything after only shows on the full post page. Without the marker, InkStone auto-excerpts the first ~500 characters of readable text.

### Publishing & structure

- **Private notes** — notes without `website: true` are invisible as web pages but fully queryable by Dataview; navigating to their URL shows a styled placeholder
- **Auto-listings** — folders with no explicit index file get an auto-generated listing page automatically
- **Banner images** — `banner: "url"` in frontmatter for a hero image; `banner_x`/`banner_y` control the focal point
- **Vault-wide attachments** — media resolution falls back to vault root `_attachments/`, then `ATTACHMENTS_PATH` from `.env`
- **Favicon** — default InkStone favicon included; override by placing `favicon.ico` or `favicon.png` in your vault root
- **Author field** — `author:` frontmatter (string or list) shown below the post title and in JSON-LD
- **Date last modified** — `updated:` frontmatter shows "Updated …" in post meta and populates `dateModified` in JSON-LD
- **Site icon** — `icon: path/to/image` shows an image beside the site title; cascades to all child pages unless overridden
- **Custom header title** — `site_title: My Brand` changes the displayed title in the header; also cascades to child pages

### Navigation & discovery

- **Full-text search** — `/search` with tag filter and autofocus on the query field; opt-in via `show_search: true` on the root homepage
- **Tags** — `tags:` frontmatter + inline `#hashtag` body mentions; clickable badges; `/tag/<name>` archive pages; `/tags` index opt-in via `show_tags: true`
- **Breadcrumb navigation** — `Home › Section › Post` trail; useful for nested paths like `/gallery/arts/post`
- **Nav pinning** — `menu_order: N` in any note's frontmatter pins it to the top nav; lower = further left
- **Related posts** — automatic "See also" section scored by shared tags and section; top four results
- **Next / previous navigation** — prev/next links at the bottom of each post following listing reading order: featured posts first (by `priority:` then `date:` descending), then regular posts (by `date:` descending). No back arrow on the first post in the sequence.
- **Pagination** — listing pages paginate at 20 posts per page
- **Reading time** — estimated reading time shown on post pages and listing cards

### SEO & feeds

- **RSS feed** — latest 20 posts at `/feed.xml`; per-section feeds at `/blog/feed.xml`, `/gallery/feed.xml`, etc.
- **Sitemap** — auto-generated from all published routes at `/sitemap.xml`
- **Health check** — `/healthz` returns `200 {"status":"ok","version":…,"pages":N}` once the vault is loaded (`503` while starting). The Docker image ships a `HEALTHCHECK` that polls it; point Coolify's health check at the same path.
- **robots.txt** — auto-generated at `/robots.txt`; allows all major AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot) and references the sitemap
- **llms.txt** — auto-generated at `/llms.txt` following the llmstxt.org standard; lists site sections and recent posts with summaries to help AI systems understand the site's content
- **OpenGraph / Twitter Card** — per-page meta tags for rich link previews; uses banner image if set
- **JSON-LD structured data** — Article, Book, and WebSite schemas for rich Google results

### Developer experience

- **Hot-reload** — the server watches your notes (`.md`, `.base`, `.canvas`) and reloads the vault when one is added, changed, renamed or deleted; no restart needed. Editor state (`.obsidian/`), git internals and other hidden files are ignored, so opening a note in Obsidian never triggers a reload
- **Syntax highlighting** — fenced code blocks get language labels, a copy button, and Tokyo Night Dark theme via highlight.js
- **Dark / light / system mode** — three-state toggle (☾ / ☀ / ⊙) in the header; System follows `prefers-color-scheme` and tracks OS changes live; preference persisted in `localStorage` (absent = System)
- **Inline body tags** — `#hashtag` mentions in the note body are collected as tags; merged with frontmatter `tags:`
- **Mobile nav** — nav links wrap below the site title on narrow viewports (≤ 600 px)
- **Print stylesheet** — `@media print` hides nav and interactive chrome, resets colours, appends link URLs inline
- **Custom 404** — styled 404 page consistent with the rest of the site
- **Docker-ready** — pass `VAULT_REPO` as a build arg to clone your private vault at deploy time
- **Private note access** — add `access_token: secret` to a note's frontmatter; share its URL with `?token=secret`; the token unlocks that specific note and is stored in a session cookie. A global `ACCESS_TOKEN` env var acts as a master key that unlocks all private notes

### Multilingual

- **Language routing** — add a two-letter suffix to any filename (`Post_RU.md`), or set `lang:` in frontmatter; non-default pages use `/{lang}` only when the translated slug matches the default-language slug (`/post/ru`), while different slugs (manual or transliterated) stay unsuffixed (`/about` ↔ `/obo-mne`); language toggle in header; `hreflang` meta tags; auto-redirect for missing translations; "not yet translated" placeholder for content that exists only in a non-default language
- **UI string translations** — create a vault note with `type: translations` and a `lang:` code; put key/value pairs in a fenced `yaml` block in the note body (no `website: true` needed); covers all fixed UI text: section headings (Featured, All Posts, Contents, See also), meta labels (Updated, by, min read, built with), breadcrumb Home, nav items (Search, Tags), and date localisation via `date_format` and individual month name keys. One note per language.

---

## Frontmatter reference

```yaml
---
website: true         # required to publish the note as a web page
type: homepage        # optional: homepage | listing | book | translations
                      #   homepage     — serves this note's content at the section root URL
                      #   listing      — auto-generates a post index at the section root URL
                      #   book         — uses the book template with cover/metadata header
                      #   translations — UI string overrides for a language (no website: needed);
                      #                  key/value pairs go in a fenced yaml block in the note body
featured: true        # optional: highlight this post in the section's featured area
show_search: true     # root homepage only: show a Search link in the top nav
show_tags: true       # root homepage only: show a Tags link in the top nav
date: 2026-01-15
title: My Post        # optional; overrides H1 and filename
slug: my-post         # optional; auto-generated from title if omitted (non-ASCII titles are
                      #   transliterated — e.g. Cyrillic → Latin — before slug generation)
priority: 0           # featured posts only; lower = higher (date breaks ties)
summary: "..."        # shown on listing pages; auto-derived from content if omitted
menu_order: 1         # pin to top nav; lower number = further left; appended after section links
nav_hidden: true      # listing/homepage only: hides section from the top nav while keeping it
                      #   routable; visitors can still reach it via direct link or wiki-link
banner: "https://example.com/image.jpg"
banner_x: 0.5         # horizontal focal point (0–1)
banner_y: 0.4         # vertical focal point (0–1)
aliases:
  - alternate name    # extra wiki-link targets that resolve to this post
author: "Jane Doe"    # optional; shown in post meta and JSON-LD (string or list)
updated: 2026-04-01   # optional; shown as "Updated …" when different from date
icon: _attachments/logo.png  # optional; image shown beside the site title in the header;
                              #   cascades to all child pages unless overridden at a lower level
site_title: "My Brand"       # optional; replaces the website name displayed in the header;
                              #   cascades to child pages the same way as icon
language: en          # root homepage only: sets the default site language (e.g. "en", "ru", "fr")
default_theme: dark   # root homepage only: initial theme for new visitors — "dark", "light", or
                      #   "system" (follow OS). Defaults to "system" if omitted. Visitors can always
                      #   override with the toggle; their choice is saved in localStorage.
lang: ru              # per-note: marks this note as a specific language variant; also set
                      #   automatically by filename suffix (_RU.md → ru, _FR.md → fr)
tags:                 # user content tags — shown as badges, used for /tag/<name> archive pages,
  - python            #   search filtering, related posts, and Dataview FROM queries
  - philosophy        #   body #hashtags are also collected as tags automatically
access_token: secret  # optional; notes without `website: true` are private by default;
                      #   set this to grant access via ?token=secret in the URL
---
```

---

## Running locally

**Requirements:** Python 3.11+

```bash
git clone https://github.com/airenare/InkStone
cd inkstone

pip install -r requirements.txt

python3 app.py
# → http://127.0.0.1:8000
```

With no configuration, the server falls back to `Documentation_Website/` so you get a working site immediately. Point it at your own vault by setting `VAULT_PATH`:

```bash
echo "VAULT_PATH=/path/to/your/vault" > .env
python3 app.py
```

The server hot-reloads when vault files change. When run with `python3 app.py`, set `PORT` to change the listen port (default `8000`).

**Dev source-map API (optional).** Set `INKSTONE_DEV_API=1` to enable `GET /__inkstone/source-map`, a JSON map of every vault file to its served URL (`{"version", "files": [{"file", "url", "published", "private", "has_own_token"}]}`; unpublished notes are `private` and keep their URL since the master `ACCESS_TOKEN` unlocks them, `url` is `null` only for unpublished homepage/listing/feed notes, and unpublished `.base`/`.canvas` files are absent). Editor integrations such as the Obsidian plugin use it. The route is not registered (404) unless the flag is on; leave it off in production.

**What the site serves from your vault.** Media only: `/attachments/...` serves non-hidden image, video, audio and PDF files. Other files are never served, and notes inside hidden folders are never loaded as pages.

**Exit when stdin closes (optional).** Set `INKSTONE_EXIT_ON_STDIN_EOF=1` and the server exits as soon as its stdin reaches EOF, including the Flask reloader's worker. An editor integration that starts InkStone with a pipe on stdin (the Obsidian plugin does) uses this so the server dies with its parent, even after a crash or force-quit. Leave it off when running from a terminal or a service manager: with stdin closed or redirected from `/dev/null`, the server exits immediately.

---

## Documentation website

The repo ships with `Documentation_Website/` — the official InkStone docs as a self-hosted InkStone vault. Serve it to get a fully interactive, searchable documentation site:

```bash
VAULT_PATH=Documentation_Website python3 app.py
```

Covers Getting Started, Writing, Site Structure, Features, and Deployment across 33 pages. It's a real InkStone vault — everything you see in the docs (Dataview queries, canvas boards, base table views, callouts, transclusion) is live and rendered by the engine itself.

---

## Docker

Pull the pre-built image from GitHub Container Registry — no build step needed:

```bash
docker pull ghcr.io/airenare/inkstone:latest
docker run -p 8000:8000 \
  -e VAULT_REPO=https://<token>@github.com/you/your-vault \
  ghcr.io/airenare/inkstone:latest
```

Or build from source if you need local modifications:

```bash
docker build -t inkstone .
docker run -p 8000:8000 -v /path/to/vault:/vault inkstone
```

---

## Deployment (Coolify + pre-built image)

The recommended production setup uses the pre-built image from GHCR. Your vault lives in its own private GitHub repo; the InkStone image is rebuilt automatically on every push to `main`.

### 1. Add a Coolify application

In Coolify → New Resource → **Docker Image**. Set the image to:

```
ghcr.io/airenare/inkstone:latest
```

Set environment variables (`VAULT_REPO`, `SECRET_KEY`, etc.) in Coolify's env section — they are passed to the container at runtime and the entrypoint clones/pulls the vault on start.

Under the app's **Health Checks** tab, enable the health check with path `/healthz`, port `8000`, method `GET`, expected status `200`. The image also has a built-in `HEALTHCHECK`, so Docker marks the container healthy or unhealthy even without this setting.

### 2. Vault webhook → Coolify redeploy

In your vault's GitHub repo:

- **Settings → Webhooks → Add webhook**
- Payload URL: your Coolify app's redeploy webhook (found in the app's **Webhooks** tab)
- Content type: `application/json`
- Trigger: **Just the push event**

From then on:

```
edit note in Obsidian → git push vault → GitHub webhook → Coolify pull latest image → site updated
```

### 3. Auto-update when InkStone itself updates

The repo ships a GitHub Actions workflow that builds and pushes a fresh image to GHCR on every push to `main`. To have your Coolify instance pick it up automatically, add two Actions secrets in your fork (Settings → Secrets and variables → Actions): `COOLIFY_WEBHOOK` (the deploy URL from the app's Webhooks tab) and `COOLIFY_TOKEN` (a Coolify API token with deploy permission, from Keys & Tokens → API tokens). The workflow sends the token as a Bearer header and skips the step if `COOLIFY_WEBHOOK` is unset.

---

## Project structure

```
app.py                  Flask app, single catch-all route
config.py               Loads .env, VAULT_PATH, tag constants
obsidian_syntax.py      Obsidian-specific converters: wiki-links, callouts, embeds, math, block IDs
tasks.py                Server-side Obsidian Tasks query engine (```tasks blocks)
dataview.py             Server-side Dataview query engine (TABLE/LIST/FROM/WHERE/SORT/LIMIT/GROUP BY)
bases.py                Obsidian Bases renderer (type:table filtered views)
canvas.py               Canvas renderer (nodes + SVG edges → HTML)
converters.py           Markdown pipeline coordinator; canvas + base embed converters
posts.py                Four-pass vault loader, ALL_POSTS, SECTION_ROUTES, LANG_GROUPS
view_helpers.py         Pure view utilities: breadcrumbs, adjacent posts, related posts
frontend/
  templates/            base, index, post, listing, book, private, search, tag, 404
  static/               base.css, callouts-base.css, code.css, theme-*.css (7 built-in themes)
Documentation_Website/  Official documentation site (an InkStone vault — serve with VAULT_PATH)
Dockerfile
```

The import chain is strictly one-way: `config ← obsidian_syntax / dataview ← converters ← posts ← app`. `canvas.py` uses a lazy import inside `convert_canvas_embed()` to avoid a circular dependency.

---

## License

[PolyForm Noncommercial 1.0.0](LICENSE) — free for personal and non-commercial use; commercial use requires permission from the author.
