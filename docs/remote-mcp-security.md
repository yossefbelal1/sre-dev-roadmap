# Remote MCP Security and Authentication

- ChatGPT uses OAuth 2.1 authorization code with PKCE. The server publishes protected-resource and authorization-server metadata through the MCP SDK.
- A private passphrase gates OAuth consent. Store a random value of at least 24 characters in the host secret manager. The server compares it in constant time and never returns it to tools. Login attempts are rate limited per source IP; OAuth state and codes expire.
- GitHub credential is provided only by `GITHUB_TOKEN` at runtime. Minimum permissions are Actions read/write and Contents read-only on this one repository. The MCP process sends it only to the fixed GitHub API host and fixed repository/workflow paths.
- Write calls require authenticated OAuth scopes. `update_progress` also requires `confirm_update=true` for non-dry-run; `Completed` requires the separate `confirm_completed=true`, and any supplied `evidence_url` must pass public HTTPS allowlist and DNS checks.
- Tool inputs are length/format checked. Item IDs are loaded from the live ledger. Status transitions are validated locally and again by `scripts/update_progress.py` in the workflow.
- User supplied notes are checked for credential patterns, email, local paths and private profile references. The output exposes an allowlist of ledger fields, omits history, and scans returned text before sending.
- GitHub API errors are reduced to status-only messages; auth headers and request bodies are not logged. Never enable HTTP header logging at the host.
- The process has no access to Dropbox and the repository privacy guard continues to exclude the private Master Profile.
- Production ingress must enforce HTTPS. Restrict replicas to one until OAuth token and pending authorization state use a shared store. Refresh tokens rotate and are short-lived only in memory; restarting the process requires reconnecting.

## Threats and limits

The single-user passphrase authorization is a low-cost interim identity gate. It does not provide per-user audit identity, centralized revocation or distributed token storage. Use a managed OAuth provider and GitHub App installation tokens before exposing the service to multiple people. Avoid storing private notes in public progress updates; the existing workflow privacy guard remains a second validation layer.

## Engineering review addendum (2026-12-12)

- The authorization server stores client registrations, pending authorization state, authorization codes, access tokens and refresh tokens only in process memory. `WEB_CONCURRENCY` must equal `1`; startup fails otherwise. Do not configure more than one process or replica. A restart or replacement loses registrations and grants; reconnect ChatGPT to register and authorize again. There is no supported backup/restore of OAuth state. A shared durable OAuth store is required before horizontal scaling.
- Authorization codes are one-time, short-lived and PKCE-bound. Access tokens expire after one hour; refresh tokens expire after 30 days and rotate on use. Reusing a rotated refresh token fails. Revocation removes the associated access/refresh pair. Read tools require `roadmap:read`; `update_progress` requires `roadmap:write`.
- Evidence URLs are HTTPS-only, restricted to approved public evidence hosts and default port 443. DNS results must all be global addresses; literal private, loopback, link-local, reserved and non-global IPs are rejected. The service does not fetch evidence URLs or follow redirects. This avoids DNS-rebinding and redirect-based SSRF; it confirms URL policy only, not that the evidence page is reachable or proves the claim. The GitHub Actions validator remains the final completion gate.
- Keep `GITHUB_TOKEN` and `MCP_LOGIN_PASSPHRASE` only in the hosting provider's secret manager. Never put secrets in images, source, CI logs or ChatGPT messages. Rotate the GitHub credential at the host and restart the single instance; existing OAuth access must be revoked or allowed to expire and clients reconnected after OAuth state is reset.
