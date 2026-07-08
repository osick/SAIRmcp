from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import httpx


class SairApiError(Exception):
    """Raised when the API returns {"ok": false, "error": ...} or a non-2xx status."""

    def __init__(
        self,
        code: str,
        message: str,
        status: int,
        details: dict[str, Any],
        retry_after: int | None = None,
    ) -> None:
        super().__init__(code, message, status, details)
        self.code = code
        self.message = message
        self.status = status
        self.details = details
        self.retry_after = retry_after

    def __str__(self) -> str:
        return f"[{self.status} {self.code}] {self.message}"


def _clean(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if not params:
        return None
    return {k: v for k, v in params.items() if v is not None}


def _raise_for_error(resp: httpx.Response) -> None:
    body = resp.json()
    err = body.get("error", {}) or {}
    retry_after_header = resp.headers.get("Retry-After")
    retry_after = (
        int(retry_after_header)
        if retry_after_header and retry_after_header.isdigit()
        else None
    )
    raise SairApiError(
        code=err.get("code", "UNKNOWN_ERROR"),
        message=err.get("message", "(no message)"),
        status=resp.status_code,
        details=err.get("details") or {},
        retry_after=retry_after,
    )


class SairClient:
    """Thin HTTP wrapper over the SAIR Competition Public API."""

    def __init__(self, api_key: str, base_url: str, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self._http = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        resp = self._http.request(method, path, params=_clean(params), json=json)
        if resp.status_code == 204:
            return None
        body = resp.json()
        if body.get("ok") is True:
            return body["data"]
        _raise_for_error(resp)

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self.request("POST", path, json=json)

    def patch(self, path: str, json: dict[str, Any]) -> Any:
        return self.request("PATCH", path, json=json)

    def put(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self.request("PUT", path, json=json)

    def delete(self, path: str) -> None:
        self.request("DELETE", path)

    def request_text(self, method: str, path: str, params: dict[str, Any] | None = None) -> str:
        resp = self._http.request(method, path, params=_clean(params))
        if resp.status_code >= 400:
            _raise_for_error(resp)
        return resp.text

    def stream_sse(self, path: str, timeout: float = 30) -> Iterator[str]:
        with self._http.stream(
            "GET", path, headers={"Accept": "text/event-stream"}, timeout=timeout
        ) as resp:
            if resp.status_code >= 400:
                resp.read()
                _raise_for_error(resp)
            for line in resp.iter_lines():
                if line.startswith("data:"):
                    yield line[len("data:") :].strip()

    def close(self) -> None:
        self._http.close()
