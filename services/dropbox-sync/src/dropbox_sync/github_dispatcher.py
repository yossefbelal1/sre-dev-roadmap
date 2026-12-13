"""Minimal GitHub Actions workflow_dispatch client for the transactional outbox."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

import httpx

from dropbox_sync.models import GitHubOutboxItem


class GitHubDispatchError(Exception):
    """Base error for outbound GitHub Actions workflow dispatch calls."""


class GitHubPermanentDispatchError(GitHubDispatchError):
    """Non-retriable dispatch rejection (e.g., invalid workflow inputs 422)."""


class GitHubTransientDispatchError(GitHubDispatchError):
    """Retriable transient HTTP 429/5xx or network error."""

    def __init__(self, message: str, *, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


@runtime_checkable
class GitHubDispatcher(Protocol):
    """Abstract interface for dispatching verified progress updates to GitHub Actions."""

    async def dispatch_progress_update(self, item: GitHubOutboxItem) -> None:
        """Trigger workflow_dispatch for one validated outbox record."""
        ...


def _parse_retry_after(response: httpx.Response) -> float | None:
    raw = response.headers.get("Retry-After")
    if not raw:
        return None
    try:
        value = float(raw)
        return value if value >= 0 else None
    except ValueError:
        return None


def build_dispatch_payload(item: GitHubOutboxItem, *, ref: str) -> dict[str, Any]:
    """Construct the GitHub workflow_dispatch request body for update-progress.yml."""
    return {
        "ref": ref,
        "inputs": {
            "item_id": item.item_id,
            "status": item.status,
            "evidence_url": item.evidence_url or "",
            "notes": item.notes,
            "confirm_completed": "true" if item.confirm_completed else "false",
            "dry_run": "false",
        },
    }


class HttpxGitHubDispatcher:
    """Async GitHub REST API v3 dispatcher (dispatches only; zero run polling)."""

    def __init__(
        self,
        *,
        token: str,
        repository: str,
        workflow_id: str = "update-progress.yml",
        ref: str = "main",
        api_base: str = "https://api.github.com",
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 20.0,
    ) -> None:
        self._token = token.strip()
        self._repository = repository.strip().strip("/")
        self._workflow_id = workflow_id.strip()
        self._ref = ref.strip() or "main"
        self._api_base = api_base.strip().rstrip("/") or "https://api.github.com"
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout_seconds)

    async def aclose(self) -> None:
        """Close the underlying httpx client if owned by this instance."""
        if self._owns_client:
            await self._client.aclose()

    async def dispatch_progress_update(self, item: GitHubOutboxItem) -> None:
        """Send workflow_dispatch to update-progress.yml; expect HTTP 204."""
        if not self._token:
            raise GitHubPermanentDispatchError("GITHUB_TOKEN is not configured.")
        if "/" not in self._repository:
            raise GitHubPermanentDispatchError(
                f"GITHUB_REPOSITORY must be owner/repo, got {self._repository!r}."
            )

        url = (
            f"{self._api_base}/repos/{self._repository}/actions/workflows/"
            f"{self._workflow_id}/dispatches"
        )
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        }
        body = build_dispatch_payload(item, ref=self._ref)

        try:
            response = await self._client.post(url, headers=headers, json=body)
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            raise GitHubTransientDispatchError(
                "Network error calling GitHub workflow_dispatch."
            ) from exc

        status = response.status_code
        if status in {200, 201, 204}:
            return
        if status == 429 or status >= 500:
            raise GitHubTransientDispatchError(
                f"GitHub workflow_dispatch transient failure (status={status}).",
                retry_after=_parse_retry_after(response),
            )
        if status == 422:
            raise GitHubPermanentDispatchError(
                "GitHub workflow_dispatch rejected inputs or workflow ref (status=422)."
            )
        if status in {401, 403}:
            raise GitHubPermanentDispatchError(
                f"GitHub workflow_dispatch authorization failed (status={status})."
            )
        if status == 404:
            raise GitHubPermanentDispatchError(
                "GitHub workflow_dispatch target repository or workflow not found (status=404)."
            )
        raise GitHubDispatchError(f"GitHub workflow_dispatch unexpected status={status}.")
