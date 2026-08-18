"""Privacy-minimized request correlation and allowlisted stdout events."""

import contextvars
import json
import math
import secrets
import sys
import time
from datetime import datetime, timezone


request_id = contextvars.ContextVar("watchalot_request_id", default=None)
_ALLOWED = {"timestamp", "level", "event", "id", "method", "resolver", "status", "duration"}
_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
_EVENTS = {"request_complete", "security_event"}


def new_request_id():
    return secrets.token_hex(16)


def _method(value):
    return value if isinstance(value, str) and value in _METHODS else "OTHER"


def _resolver(value):
    if not isinstance(value, str) or len(value) > 160 or any(character not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_/-<>:." for character in value):
        return "unresolved"
    return value


def _status(value):
    return value if isinstance(value, int) and 100 <= value <= 599 else 500


def _duration(value):
    if isinstance(value, (int, float)) and math.isfinite(value):
        return round(min(max(value, 0), 3600), 6)
    return 0


def emit(event, **fields):
    """Write one safe JSON line; discard every field outside the allowlist."""
    try:
        value = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": "WARNING" if event == "security_event" else "INFO",
            "event": event if event in _EVENTS else "request_complete",
            "id": fields["id"] if isinstance(fields.get("id"), str) and len(fields["id"]) == 32 and all(character in "0123456789abcdef" for character in fields["id"]) else new_request_id(),
            "method": _method(fields.get("method")),
            "resolver": _resolver(fields.get("resolver")),
            "status": _status(fields.get("status")),
            "duration": _duration(fields.get("duration")),
        }
        sys.stdout.write(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n")
    except Exception:
        # Observability must never change request behavior or serialize an exception.
        try:
            sys.stdout.write('{"event":"observability_fallback","level":"ERROR"}\n')
        except Exception:
            pass


class ObservabilityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        identifier = new_request_id()
        token = request_id.set(identifier)
        started = time.monotonic()
        response = None
        try:
            response = self.get_response(request)
            return response
        finally:
            status = _status(getattr(response, "status_code", 500))
            resolver = getattr(getattr(request, "resolver_match", None), "route", None) or "unresolved"
            emit("request_complete", id=identifier, method=request.method, resolver=resolver, status=status, duration=time.monotonic() - started)
            if response is not None:
                response["X-Request-ID"] = identifier
            request_id.reset(token)
