"""Zero-dependency Python client for the MailCheck disposable-email API.

Docs: https://mailcheck.moersbergerit.de/api.html
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Callable

DEFAULT_BASE_URL = "https://mailcheck.moersbergerit.de"


class MailCheckError(RuntimeError):
    """Raised when the MailCheck API returns an HTTP or network error."""

    def __init__(self, message: str, status_code: int | None = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class MailCheckClient:
    """Minimal client for https://mailcheck.moersbergerit.de/api/v1/*."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 8.0,
        transport: Callable[[str, str, dict[str, str], bytes | None, float], tuple[int, bytes]] | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._transport = transport or self._default_transport

    @staticmethod
    def _default_transport(
        method: str, url: str, headers: dict[str, str], body: bytes | None, timeout: float
    ) -> tuple[int, bytes]:
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()
        except urllib.error.URLError as exc:
            raise MailCheckError(f"Network error calling MailCheck API: {exc.reason}") from exc

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers = {
            "Accept": "application/json",
            "User-Agent": "mailcheck-api-client-python/1.0",
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        body: bytes | None = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload).encode("utf-8")

        status, raw = self._transport(method, url, headers, body, self.timeout)
        try:
            data = json.loads(raw.decode("utf-8")) if raw else {}
        except ValueError as exc:
            raise MailCheckError(f"Invalid JSON response (HTTP {status})", status_code=status) from exc

        if status >= 400:
            raise MailCheckError(f"MailCheck API error (HTTP {status})", status_code=status, payload=data)
        return data

    def check_email(self, email: str) -> dict[str, Any]:
        """Check a single email address via POST /api/v1/pruefen."""
        if not email or not isinstance(email, str):
            raise ValueError("email must be a non-empty string")
        return self._request("POST", "/api/v1/pruefen", {"email": email.strip()})

    def check_batch(self, emails: list[str]) -> dict[str, Any]:
        """Check multiple email addresses via POST /api/v1/pruefen/stapel."""
        if not emails:
            raise ValueError("emails must not be empty")
        return self._request("POST", "/api/v1/pruefen/stapel", {"emails": [e.strip() for e in emails]})

    def check_domains(self, domains: list[str]) -> dict[str, Any]:
        """Check multiple domains via POST /api/v1/domains/pruefen."""
        if not domains:
            raise ValueError("domains must not be empty")
        return self._request("POST", "/api/v1/domains/pruefen", {"domains": [d.strip().lower() for d in domains]})

    def status(self) -> dict[str, Any]:
        """Retrieve current list count and last update timestamp via GET /api/v1/stand."""
        return self._request("GET", "/api/v1/stand")

    def should_block(self, email: str, block_aliases: bool = False) -> bool:
        """Convenience helper: returns True if recommendation is 'ablehnen' (or alias if block_aliases=True)."""
        res = self.check_email(email)
        if res.get("empfehlung") == "ablehnen":
            return True
        if block_aliases and res.get("ergebnis") == "alias":
            return True
        return False
