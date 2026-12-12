# Remote MCP Deployment and ChatGPT Connection

Because OpenAI retired legacy Custom GPT Actions on December 11, 2026 in favor of **Plugins and Custom MCP Servers**, this repository provides a remote **Streamable HTTP MCP server** (`integrations/mcp/server.py`) secured by **OAuth 2.1 + PKCE + Dynamic Client Registration**.

## Hosting Options (Always-On Public HTTPS Container)

GitHub Pages serves static assets only and cannot run the Python OAuth/MCP service. Deploy the container from the repository root using any container host that provides public HTTPS and secret env vars:

### Option A: Render (Free Web Service via `render.yaml`)
1. Connect repository `yossefbelal1/sre-dev-roadmap` in Render (**New -> Blueprint** or **Web Service -> Docker** using [`render.yaml`](../render.yaml)).
2. `server.py` automatically detects Render's `RENDER_EXTERNAL_URL` (`https://<service>.onrender.com`) when `MCP_PUBLIC_URL` is left unset.
3. In Render **Environment Variables / Secret Files**, set only:
   - `MCP_LOGIN_PASSPHRASE`: random secret (>= 24 chars) used on the HTTPS OAuth consent screen.
   - `GITHUB_TOKEN`: fresh repository-scoped Fine-Grained PAT for `yossefbelal1/sre-dev-roadmap` with **Actions: Read and write** and **Contents: Read-only** only.
4. Confirm `https://<service>.onrender.com/healthz` returns `{"status":"ok"}`.

### Option B: Google Cloud Run / Fly.io / Railway
- **Build context:** repository root
- **Dockerfile:** `integrations/mcp/Dockerfile`
- **Port:** `8000` (reads host-injected `PORT`)
- **Health check:** `/healthz`
- **Replicas:** `1` (OAuth state is single-process in-memory)
- **Public endpoint:** `https://<host-domain>/mcp`

## Secret Setup Rules

Set `MCP_LOGIN_PASSPHRASE`, `GITHUB_TOKEN`, and (outside Render/Railway auto-detection) `MCP_PUBLIC_URL` strictly inside the hosting provider's secret manager. Never commit secrets to git, issues, logs, or ChatGPT prompts, and never reuse any previously exposed token.

## Connecting to ChatGPT (Custom MCP Server)

1. Open ChatGPT Web (**Plugins** -> click `+` -> **Add custom MCP server**).
2. Enter:
   - **Name:** `SRE Dev Roadmap`
   - **Connection URL:** `https://<your-deployed-host>/mcp`
   - **Authentication:** `OAuth` (ChatGPT uses OAuth 2.1 discovery + Dynamic Client Registration automatically)
3. Accept the standard external-plugin confirmation and complete the browser OAuth prompt by entering your `MCP_LOGIN_PASSPHRASE` on `https://<your-deployed-host>/oauth/authorize`.
4. Test safely in chat first with a read (`get_current_progress`) or `update_progress` with `dry_run=true` before allowing real milestone transitions (`confirm_update=true`).

## Verification Gate

Deployment is live only after:
1. `GET https://<your-deployed-host>/healthz` returns `HTTP 200`.
2. `GET https://<your-deployed-host>/.well-known/oauth-authorization-server` returns `HTTP 200`.
3. ChatGPT completes OAuth login, lists all three tools (`get_current_progress`, `update_progress`, `get_workflow_status`), and passes a `dry_run=true` workflow dispatch without altering `static/data/progress.json`.
