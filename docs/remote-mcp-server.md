# SRE Dev Roadmap Remote MCP Server

## Architecture

```mermaid
flowchart LR
  ChatGPT[ChatGPT custom MCP connection\nOAuth 2.1 + PKCE] -->|Streamable HTTP /mcp| MCP[Remote MCP service]
  MCP -->|public, read-only GET| Pages[GitHub Pages progress.json]
  MCP -->|Actions: write, Contents: read| Actions[Existing update-progress.yml]
  Actions -->|scripts/update_progress.py + privacy guard| Ledger[static/data/progress.json]
  Actions -->|build + deploy| Pages
  Dropbox[(Private Dropbox Master Profile)] -. never accessed .-> MCP
```

The service reads only the public sanitized ledger. It does not mount or call Dropbox. It dispatches updates to the existing `update-progress.yml` workflow and never writes the ledger itself. The workflow remains the sole validation, commit and deployment authority.

## Tools

| Tool | Purpose |
| --- | --- |
| `get_current_progress` | Read decoded, field-filtered public progress. Private top-level fields and history are omitted. |
| `update_progress` | Validate inputs and dispatch the existing workflow. `dry_run=true` validates and builds without committing or deploying. A real change additionally requires `confirm_update=true`; `Completed` requires `confirm_completed=true` (and optional `evidence_url` values must pass public HTTPS allowlist/SSRF validation). |
| `get_workflow_status` | Return recent run ID, status, conclusion, URL and timestamps. |

`Blocked -> Completed` and direct `Completed` updates to `category == "module"` (as well as `applicable == false` items) are rejected before dispatch. The existing Python validator remains authoritative and repeats the validation in Actions.

## Health and runtime

- MCP endpoint: `/mcp` (Streamable HTTP)
- Health endpoint: `/healthz`
- One process/replica is required because the built-in OAuth authorization state is in memory.
- Use TLS at the host/reverse proxy; set `MCP_PUBLIC_URL` to the exact public HTTPS origin.
- Logs contain request-independent operational messages; token values and request bodies are never logged.
- Evidence URLs are HTTPS-only, DNS checked for public IP addresses, redirect checked and fetched with a short timeout.

## Local run

Create an isolated Python environment, install `requirements.txt`, set the values from `.env.example`, then run `python server.py`. Use a local `MCP_PUBLIC_URL` only for local protocol tests; production requires HTTPS.

Run validation tests with `pytest -q integrations/mcp/test_server.py` from this directory. Tests do not call GitHub or alter progress data.

## Operational limits

The OAuth authorization page uses a host-stored passphrase as a simple single-user gate. OAuth access tokens are short lived and in-memory; restart requires reconnecting. For multi-user or multi-replica production, replace the passphrase gate and in-memory OAuth store with a managed identity provider and shared token store. The GitHub credential is held only in the host secret manager and must be scoped to this repository.

## Engineering review addendum (2026-12-12)

- The server enforces separate `roadmap:read` and `roadmap:write` scopes at each tool entry point. `get_current_progress` and `get_workflow_status` require only read access; `update_progress` requires write access.
- Evidence URL validation is HTTPS-only, uses approved hosts and port 443, resolves hostnames and rejects any non-global DNS answer. It does not make outbound requests or follow redirects, so it is SSRF resistant but does not establish link reachability. Tool output distinguishes `dispatch_accepted`, `in_progress`, `succeeded` and `failed`; only a verified completed workflow result is called successful.
- OAuth state is in memory and the process enforces exactly one worker. Back up only the hosting secret values securely; OAuth registrations and grants cannot be backed up. A process restart requires the ChatGPT connection to reconnect and complete OAuth again. Configure one replica and one worker until a shared durable OAuth store is introduced.
