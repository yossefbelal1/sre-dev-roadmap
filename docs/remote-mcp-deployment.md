# Remote MCP Deployment and ChatGPT Connection

## Host requirements

Use a managed container host that supports public HTTPS, health checks, secret environment variables and a single always-on process. Configure:

- Build context: repository root
- Dockerfile: `integrations/mcp/Dockerfile`
- Port: `8000` (or inject the host-provided `PORT`)
- Health check: `/healthz`
- Replicas: one until OAuth state is moved to shared persistent storage
- Public endpoint: `https://<host-domain>/mcp`

Do not use GitHub Pages for the MCP server; Pages serves static files and cannot host the HTTP/OAuth runtime. Keep the existing Pages build and deployment unchanged.

## Secret setup

Set `MCP_PUBLIC_URL`, `MCP_LOGIN_PASSPHRASE`, and `GITHUB_TOKEN` in the hosting provider's secret manager. Do not add real values to GitHub files, issues, logs, or ChatGPT messages.

The GitHub token must be repository-scoped to `yossefbelal1/sre-dev-roadmap` with **Actions: Read and write** and **Contents: Read-only**, and no other permissions. A GitHub App installation token is preferred if the host can refresh it; otherwise use a newly issued fine-grained token stored only as a host secret. Never use the previously exposed credential.

## ChatGPT connection

The current custom MCP connection flow supports OAuth (including OAuth discovery) or no authentication; it does not provide the fixed Bearer API key field used by Custom GPT Actions. This service uses OAuth 2.1 authorization code with PKCE and dynamic client registration. In ChatGPT web, add a custom MCP server, enter the exact public endpoint ending in `/mcp`, select OAuth, complete the risk acknowledgment, and authenticate on the service's authorization page with the passphrase stored in the host secret manager. Enable only the three documented tools.

The OAuth passphrase is entered on the service's own HTTPS authorization page, never in the conversation. Do not use `No authentication` for production because it would expose write-capable tools.

## Deployment gate

Deployment is not complete until a hosting account/project exists, the host accepts the image, DNS/TLS is active, the three secrets are configured, and live MCP initialize/tool-list/tool-call tests pass. Record the live domain and deployment revision after those checks. This repository does not currently contain a hosting provider configuration or deployment credential.

## Review operations addendum (2026-12-12)

The runtime is constrained to one process and one replica because OAuth state is in memory. Host restart loses authorization state; users must reconnect and reauthorize in ChatGPT. There is no OAuth database backup to restore. Keep the GitHub credential and passphrase exclusively in the host secret manager, rotate them there, then restart the service. The container runs as UID 10001, exposes `/healthz`, disables access logging, and receives SIGTERM through the standard Python process entrypoint. Do not deploy this draft during review.
