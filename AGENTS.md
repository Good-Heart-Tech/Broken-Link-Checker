# Broken Link Checker: Agent Guidelines

Read [docs/PLAN.md](docs/PLAN.md) before making design changes and
[docs/BOT-BLOCKING.md](docs/BOT-BLOCKING.md) before touching anything that makes
outbound requests.

## What this is

A free website broken-link scanner for nonprofits, hosted at `links.nonprofittools.org`
and listed in the Nonprofit Tools Hub. Single Docker container, **no storage volume**,
in-memory state only. Public repo, AGPL-3.0-or-later.

## Do

- Keep it simple: plain functions, dataclasses, one file per concern, no ORM, no task
  queue, no cache server, no dependency-injection framework.
- Python 3.12, FastAPI, one uvicorn worker (state is in memory on purpose).
- Frontend is vanilla HTML, CSS, and JS with **no build step**. Serve from `static/`.
- Use the GHT brand tokens already in `static/styles.css`. Do not add a second palette.
- Put human wording in `app/messages.py` and editable detection data in `data/*.json`.
- Add `# SPDX-License-Identifier: AGPL-3.0-or-later` to every new source file.
- Write for non-technical nonprofit staff in all user-facing text. Say "nonprofit
  partners", never "clients". No em dashes anywhere.
- Add a test fixture whenever a platform is misdetected or a result is misclassified.

## Do not

- Make outbound requests anywhere except `app/net/safe_fetch.py`. It owns the SSRF guard.
- Render scanned content with `innerHTML`. Scanned pages are hostile input. Use `textContent`.
- Write results, logs with full URLs, or anything else to disk.
- Report a bot-blocker status (401, 403, 429, 999) as "broken". See the status taxonomy
  in the plan.
- Solve CAPTCHAs, spoof named crawlers, or log in to anything.
- Add heavy dependencies (headless browsers, databases) without approval.
- Commit secrets. Proxy settings are environment variables only.

## Run locally

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash (.venv/bin/activate on macOS and Linux)
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8080
pytest                          # runs against a scripted fake site, no internet needed
python -m app.cli example.org --pages 60   # scan from the terminal
```

Layout: `app/engine/` is the pipeline (runner, checker, extract, profiler), `app/net/` is the only
code that talks to the network, `app/scans.py` and `app/api.py` serve the browser, `static/` is the UI.

## Cache note

Cloudflare keeps CSS and JS for up to 4 hours no matter what the app says. When you change `styles.css`, `app.js` or `embed.js`, bump the `?v=` number on their tags in `static/index.html` so visitors get the new file at once.

## Ask first

- Changing limits, the status taxonomy, or the SSRF rules.
- Anything that adds storage, accounts, or third-party scripts.

<!-- GHOBS:BEGIN v0.1.19 -->
## Good Heart Open Build Standard (GHOBS)

This repo follows GHOBS `ghobs/v1`. Full rules: https://github.com/Good-Heart-Tech/Good-Heart-Open-Build-Standard (rules/ folder, one short file per rule). A repo-specific note outside this block wins over this block, and a recorded exception in app.yml wins over a rule.

Start here:
- Read `app.yml` first. It names the platform, UI profile, docs mode, brand kit and organization.
- If `app.yml` has `unanswered` values, ask the onboarding questions (rules/DOC-002.md) one at a time, offer a default, and accept "skip". Ask again about a gap at most once.
- Run `python .ghobs/ghobs.py check` before you finish.

Always:
- API first for shared UI/API workflows and integrations or automation. Use FastAPI for Python or Hono or Express for TypeScript. If the app exposes a REST API, serve `/healthz`, `/api/openapi.json` (latest stable OpenAPI) and `/api/docs` (latest stable Swagger UI, self-hosted).
- Keep business rules shared. Require equivalent UI and API outcomes where both exist, and include MCP wherever a tool exposes the workflow. Keep the inventory, exceptions and focused tests current (API-003).
- MCP is optional. Prefer a scoped API token and an external gateway for the usual internal setup. Set `mcp: false` for gateway-only apps. Use FastMCP (Python) or the official MCP SDK (TypeScript) when the app hosts MCP (MCP-001).
- Keep the back end simple and the code easy for a future volunteer or AI to update. Minimal abstractions. Match the code around you.
- Follow the branding and guidelines of the organization the app is built for (`organization` in `app.yml`), never the builder's. `brand_kit` points to its branding: `default` (that organization's kit), an Open Brand Kit Standard repo (`owner/repo`) or a URL to resources they provided (UI-003).
- Least privilege everywhere (SEC-002). Request only the Microsoft Graph and other API permissions the code uses, narrowest first (delegated over application when a user is signed in, `Sites.Selected` over `Sites.ReadWrite.All`). List each with its reason in `docs/permissions.md` and remove unused ones. Scope API tokens, CI `permissions:`, database grants, containers and app roles the same way.
- Admin and internal pages, portals and API docs sit behind a Cloudflare Access application whose policy allows only the groups that need it, on every hostname that reaches the app. The app also validates the Access token. For organizations on Microsoft Entra ID, make it the only sign-in method and turn on instant authentication. Show the app in the App Launcher. Set `access` in `app.yml` (SEC-003).
- Prefer Cloudflare Tunnel for every self-hosted service, with no inbound ports open. Never publish container ports on every interface (SEC-004).
- Every form that can be reached without passing Access has a captcha, preferably Cloudflare Turnstile, verified on the server before anything else happens (SEC-005).
- Settings toggles: on means the setting is on. Never a toggle that disables something when enabled. Name booleans positively (`alerts_enabled`).
- Font Awesome icons are self-hosted, only the icons used. No CDN.
- Tables sort, filter, have a column chooser with defaults, and export CSV (visible or all columns). Statuses are pills with an icon and text. Notifications are stacking toasts. Use the shared colors in rules/UI-006.md.
- Errors: request ID on every request, problem details (RFC 9457) from the API, a friendly UI message with a copy-for-AI button, and a clear ERROR line with the request ID in the container log. Never leak secrets.
- Docker apps: persistent data lives under `/data`, and the data volume is mounted at `/data` by default.
- Placeholder values are fictional or satirical only. No real people or organizations.
- Never commit secrets, databases or client data.
- Work must be resumable across AI tools. Link one canonical tracker from `AGENTS.md`; update the same item by stable ID with state, owner, priority, acceptance and completion evidence (WORK-001). Use that item and its handoff, not private chats. Before pausing unfinished work, save it to an approved shared location and record the ref, progress, blockers, test results and next step (AI-002).
- Keep docs current in the same change as the code, in `docs/` or the docs repo named in `app.yml`.
- When you notice the same code or style in a second repo, say so and suggest consolidating. Do not extract it without asking.

For sites meant for public discovery, set optional `website: public` and follow WEB-001 through WEB-005. Public sites use a light theme only and publish no public API: data routes serve only the site's own pages. Ship a reviewed sitemap, robots.txt and llms.txt with only approved public discovery URLs. Keep private and intentionally unindexed routes out; check accessibility even for unindexed public-facing pages. Run the public website review checklist; a local check is not proof of indexing or accessibility.
<!-- GHOBS:END -->

<!-- REPO-AI:BEGIN -->
## Repo conventions (all AI tools)

Canonical copies live in `docs/ai/`. Run `python .ghobs/ghobs.py sync` after editing those files.
Generated copies: `.cursor/rules/*.mdc` and the matching block in `.github/copilot-instructions.md`.

- [GHT OpenAPI API standard](docs/ai/openapi-api-standard.md)
<!-- REPO-AI:END -->
