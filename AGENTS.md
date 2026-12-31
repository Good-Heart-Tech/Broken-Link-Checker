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

<!-- GHOBS:BEGIN v0.2.0 -->
## Good Heart Open Build Standard (GHOBS)

A reference for best practices, not a gate. Nothing checks it, and nothing syncs it. The rules are one short page each: https://github.com/Good-Heart-Tech/Good-Heart-Open-Build-Standard (`llms.txt` lists them; private repo, usually also cloned next to this one). Before you build or change something a rule covers, read that rule. Follow it unless there is a good reason not to, and say so when you don't. This repo's own notes always win. If you can't open the standard, continue with the lines below.

Always:
- Never commit secrets, databases or client data (SEC-001).
- Ask for the least access that works: API permissions, tokens, roles and workflows (SEC-002).
- Admin and internal pages sit behind Cloudflare Access, on every hostname that reaches them (SEC-003).
- Public forms have a captcha that the server verifies (SEC-005).

Usually:
- Where one sign-in method is enough, use Cloudflare instant authentication with Entra. People already signed in to Microsoft skip the extra login screen, with the same policy and MFA (SEC-003).
- Keep the code simple, so a future volunteer or AI can update it (SIM-001). Build the API first when a UI and an API share work (API-001).
- Follow the brand of the organization the app is built for, named in `app.yml` if there is one (UI-003).
- Use made-up names in examples, and update the docs in the same change.
<!-- GHOBS:END -->

<!-- REPO-AI:BEGIN -->
## Repo conventions (all AI tools)

Read the ones that fit your work before you start. Edit them in `docs/ai/` only. Files in `.cursor/rules/` just point to them.

- [GHT OpenAPI API standard](docs/ai/openapi-api-standard.md)
<!-- REPO-AI:END -->
