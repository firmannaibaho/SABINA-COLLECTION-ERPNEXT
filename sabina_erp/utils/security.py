"""
Security, API Token Validation, Rate Limiting (60 req/min), Secure Error Sanitization,
and Audit Logging for SABINA ERP (Chapter V Internal Controls).
"""

from __future__ import annotations

import re
import time
from collections import defaultdict, deque

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

DEFAULT_RATE_LIMIT_REQUESTS = 60
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 60
TOKEN_HEADER_PATTERN = re.compile(r"^token\s+[A-Za-z0-9_-]{8,}:[A-Za-z0-9_-]{8,}$")


class RateLimitExceededError(Exception):
    """Raised when an API client exceeds allowed requests per minute."""


class SlidingWindowRateLimiter:
    """In-memory / Redis-compatible sliding window rate limiter (60 req/min default)."""

    def __init__(self, max_requests: int = DEFAULT_RATE_LIMIT_REQUESTS, window_seconds: int = DEFAULT_RATE_LIMIT_WINDOW_SECONDS):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, client_key: str, now: float | None = None) -> dict:
        ts = time.monotonic() if now is None else now
        bucket = self._buckets[client_key]
        cutoff = ts - self.window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= self.max_requests:
            raise RateLimitExceededError(
                f"Terlalu banyak permintaan API (maksimal {self.max_requests} request/{self.window_seconds} detik). "
                "Silakan coba kembali beberapa saat lagi."
            )
        bucket.append(ts)
        return {"allowed": True, "remaining": self.max_requests - len(bucket)}


_GLOBAL_LIMITER = SlidingWindowRateLimiter()


def enforce_rate_limit(client_key: str) -> dict:
    return _GLOBAL_LIMITER.check(client_key)


def verify_api_token_header(authorization_header: str | None) -> bool:
    """Validate Frappe token-based Authorization header shape (`token key:secret`)."""
    if not authorization_header:
        return False
    return bool(TOKEN_HEADER_PATTERN.match(authorization_header.strip()))


def sanitize_error_response(exc: Exception) -> dict:
    """
    Convert raw backend exceptions into safe, user-friendly Indonesian messages
    without exposing stack traces, SQL queries, MariaDB table names, or file paths.
    """
    raw = str(exc) or ""
    sensitive_patterns = (
        r"traceback",
        r"select\s+.+\s+from",
        r"`?tab[A-Z][A-Za-z0-9\s]+`?",
        r"pymysql|mariadb|mysql",
        r"[A-Za-z]:\\|/home/|/usr/",
    )
    is_sensitive = any(re.search(pat, raw, flags=re.IGNORECASE) for pat in sensitive_patterns)
    safe_message = (
        "Terjadi kesalahan pemrosesan di server. Tim teknis telah mencatat kejadian ini untuk pemeriksaan."
        if is_sensitive
        else raw
    )
    return {
        "status": "error",
        "code": exc.__class__.__name__,
        "message": safe_message,
    }


def log_security_event(action: str, doctype: str, docname: str, details: str = "", user: str | None = None):
    """Record security-sensitive actions and owner overrides into audit logs."""
    actor = user or (getattr(getattr(frappe, "session", None), "user", None) if frappe else "System")
    entry = f"[SABINA AUDIT] user={actor} action={action} doctype={doctype} name={docname} details={details}"
    if frappe and hasattr(frappe, "logger"):
        frappe.logger("sabina_security_audit").info(entry)
    return entry
