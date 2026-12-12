# Remote MCP Security and Authentication

- ChatGPT uses OAuth 2.1 authorization code with PKCE. The server publishes protected-resource and authorization-server metadata through the MCP SDK.
- A private passphrase gates OAuth consent. Store a random value of at least 24 characters in the host secret manager. The server compares it in constant time and never returns it to tools. Login attempts are rate limited per source IP; OAuth state and codes expire.
- GitHub credential is provided only by `GITHUB_TOKEN` at runtime. Minimum permissions are Actions read/write and Contents read-only on this one repository. The MCP process sends it only to the fixed GitHub API host and fixed repository/workflow paths.
- Write calls require authenticated OAuth scopes. `update_progress` also requires `confirm_update=true` for non-dry-run; `Completed` requires the separate `confirm_completed=true` and verified evidence URL.
- Tool inputs are length/format checked. Item IDs are loaded from the live ledger. Status transitions are validated locally and again by `scripts/update_progress.py` in the workflow.
- User supplied notes are checked for credential patterns, email, local paths and private profile references. The output exposes an allowlist of ledger fields, omits history, and scans returned text before sending.
- GitHub API errors are reduced to status-only messages; auth headers and request bodies are not logged. Never enable HTTP header logging at the host.
- The process has no access to Dropbox and the repository privacy guard continues to exclude the private Master Profile.
- Production ingress must enforce HTTPS. Restrict replicas to one until OAuth token and pending authorization state use a shared store. Refresh tokens rotate and are short-lived only in memory; restarting the process requires reconnecting.

## Threats and limits

The single-user passphrase authorization is a low-cost interim identity gate. It does not provide per-user audit identity, centralized revocation or distributed token storage. Use a managed OAuth provider and GitHub App installation tokens before exposing the service to multiple people. Avoid storing private notes in public progress updates; the existing workflow privacy guard remains a second validation layer.

