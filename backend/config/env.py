"""Fail-closed environment parsing for the closed-beta production profile."""

import os
import stat
from ipaddress import ip_network
from pathlib import Path
from urllib.parse import urlparse

from django.core.exceptions import ImproperlyConfigured


def required(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"{name} must be explicitly configured.")
    return value


def strong_secret(name):
    value = required(name)
    groups = sum((any(character.islower() for character in value), any(character.isupper() for character in value), any(character.isdigit() for character in value), any(not character.isalnum() for character in value)))
    repeated = any(value[index:index + 4] == value[index] * 4 for index in range(len(value) - 3))
    if len(value) < 48 or groups < 3 or repeated or "demo" in value.lower():
        raise ImproperlyConfigured(f"{name} must be a strong non-demo secret with at least 48 diverse characters.")
    return value


def boolean(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    if value.lower() not in {"true", "false"}:
        raise ImproperlyConfigured(f"{name} must be true or false.")
    return value.lower() == "true"


def csv(name, *, https=False):
    values = [value.strip() for value in required(name).split(",") if value.strip()]
    if not values:
        raise ImproperlyConfigured(f"{name} must be a non-empty explicit list.")
    for value in values:
        if "*" in value or value.startswith("."):
            raise ImproperlyConfigured(f"{name} must not contain wildcard or leading-dot entries.")
        if https:
            parsed = urlparse(value)
            if parsed.scheme != "https" or not parsed.netloc or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
                raise ImproperlyConfigured(f"{name} must contain HTTPS origins only.")
    return values


def networks(name):
    values = csv(name)
    try:
        return tuple(ip_network(value, strict=False) for value in values)
    except ValueError as error:
        raise ImproperlyConfigured(f"{name} must contain explicit IP addresses or CIDR ranges.") from error


def persistent_path(name, repository_root):
    path = Path(required(name)).expanduser()
    if not path.is_absolute():
        raise ImproperlyConfigured(f"{name} must be an absolute path.")
    # Inspect the configured spelling before resolving it: resolve() alone
    # follows both live and broken links and would hide an unsafe operator path.
    cursor = Path(path.anchor)
    for part in path.parts[1:]:
        cursor = cursor / part
        if os.path.lexists(cursor):
            try:
                details = os.lstat(cursor)
                is_junction = getattr(os.path, "isjunction", lambda _: False)
                reparse_point = getattr(details, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
                if os.path.islink(cursor) or is_junction(cursor) or reparse_point:
                    raise ImproperlyConfigured(f"{name} must not be a symlinked path.")
            except OSError as error:
                raise ImproperlyConfigured(f"{name} must be a safe persistent path.") from error
    resolved = path.resolve()
    if repository_root in resolved.parents or resolved == repository_root or any(part.lower() in {"tmp", "temp"} for part in resolved.parts):
        raise ImproperlyConfigured(f"{name} must be outside the repository and temporary locations.")
    return resolved
