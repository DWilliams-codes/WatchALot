import os
import re
import secrets
import stat
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def _reject_symlink(path):
    try:
        details = os.lstat(path)
    except OSError as error:
        raise ImproperlyConfigured("Operations persistent storage is unavailable.") from error
    is_junction = getattr(os.path, "isjunction", lambda _: False)
    reparse_point = getattr(details, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if stat.S_ISLNK(details.st_mode) or os.path.islink(path) or is_junction(path) or reparse_point:
        raise ImproperlyConfigured("Operations persistent storage is unavailable.")


def _private(path):
    if os.name != "nt" and stat.S_IMODE(os.lstat(path).st_mode) & 0o077:
        raise ImproperlyConfigured("Operations persistent storage is unavailable.")


def configured_path(value):
    """Reject configured paths containing a live or broken symlink component."""
    path = Path(value)
    if not path.is_absolute():
        raise ImproperlyConfigured("Operations persistent storage is unavailable.")
    cursor = Path(path.anchor)
    for part in path.parts[1:]:
        cursor = cursor / part
        if os.path.lexists(cursor):
            _reject_symlink(cursor)
    return path.resolve(strict=False)


def root(setting):
    original = Path(getattr(settings, setting, ""))
    if not original.is_absolute() or not os.path.lexists(original):
        raise ImproperlyConfigured("Operations persistent storage is unavailable.")
    # Check every configured component before resolving, including a broken
    # link or Windows reparse point which Path.resolve() could otherwise hide.
    value = configured_path(original)
    if not value.is_dir() or not os.access(value, os.R_OK | os.W_OK):
        raise ImproperlyConfigured("Operations persistent storage is unavailable.")
    _private(value)
    return value.resolve(strict=True)


def basename(value, suffix):
    if not _NAME.fullmatch(value or ""):
        raise ImproperlyConfigured("Operations artifact name is invalid.")
    return value + suffix


def child(parent, name):
    target = parent / name
    if target.parent.resolve(strict=True) != parent.resolve(strict=True):
        raise ImproperlyConfigured("Operations artifact location is invalid.")
    if os.path.lexists(target):
        _reject_symlink(target)
    return target


def roots():
    backup, rehearsal = root("WATCHALOT_BACKUP_ROOT"), root("WATCHALOT_REHEARSAL_ROOT")
    database = configured_path(settings.DATABASES["default"]["NAME"])
    media = root("MEDIA_ROOT")
    lock = configured_path(settings.WATCHALOT_SINGLE_INSTANCE_LOCK_PATH)
    if any(_overlap(left, right) for left, right in ((backup, rehearsal), (backup, database), (backup, media), (backup, lock), (rehearsal, database), (rehearsal, media), (rehearsal, lock))):
        raise ImproperlyConfigured("Operations roots must be private and distinct.")
    return backup, rehearsal


def _overlap(left, right):
    return left == right or left in right.parents or right in left.parents


def claim(path):
    """Atomically claim one final name before creating any related artifact."""
    partial = child(path.parent, path.name + ".partial")
    marker = child(path.parent, path.name + ".claim")
    for candidate in (path, partial, marker):
        if os.path.lexists(candidate):
            _reject_symlink(candidate)
            raise ImproperlyConfigured("Operations artifact already exists.")
    token = secrets.token_hex(16).encode()
    try:
        descriptor = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(token)
            handle.flush()
            os.fsync(handle.fileno())
    except Exception as error:
        raise ImproperlyConfigured("Operations artifact already exists.") from error
    return path, partial, marker, token


def _owned(ownership):
    _, _, marker, token = ownership
    try:
        _reject_symlink(marker)
        return marker.read_bytes() == token
    except Exception:
        return False


def _remove_if_regular(path):
    if os.path.lexists(path):
        _reject_symlink(path)
        if path.is_file():
            path.unlink()


def abandon(ownership, *, final=False):
    """Clean only names proved owned by the current claim token."""
    path, partial, marker, _ = ownership
    try:
        if _owned(ownership):
            _remove_if_regular(partial)
            if final:
                _remove_if_regular(path)
            _remove_if_regular(marker)
    except OSError:
        pass


def _sync_parent(path):
    if os.name != "nt":
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def publish(ownership):
    """Atomically expose a completed partial without replacing any final file."""
    path, partial, _, _ = ownership
    if os.path.lexists(partial):
        _reject_symlink(partial)
    if os.path.lexists(path):
        _reject_symlink(path)
        raise ImproperlyConfigured("Operations artifact publication failed.")
    if not _owned(ownership) or not partial.is_file():
        raise ImproperlyConfigured("Operations artifact publication failed.")
    try:
        os.link(partial, path)
        _remove_if_regular(partial)
        _sync_parent(path)
    except Exception as error:
        raise ImproperlyConfigured("Operations artifact publication failed.") from error


def write_claimed(ownership, value):
    """Write a claimed artifact privately, then publish it without overwrite."""
    _, partial, _, _ = ownership
    if os.path.lexists(partial):
        _reject_symlink(partial)
        raise ImproperlyConfigured("Operations artifact publication failed.")
    if not _owned(ownership):
        raise ImproperlyConfigured("Operations artifact publication failed.")
    try:
        descriptor = os.open(partial, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(value)
            handle.flush()
            os.fsync(handle.fileno())
        if os.name != "nt":
            os.chmod(partial, 0o600)
        publish(ownership)
    except Exception as error:
        raise ImproperlyConfigured("Operations artifact publication failed.") from error


def release(ownership):
    """Release only the caller's marker after success."""
    abandon(ownership)
