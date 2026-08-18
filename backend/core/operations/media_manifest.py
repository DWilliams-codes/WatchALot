import hashlib
import hmac
import json
import os
import stat

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from .paths import abandon, basename, claim, child, release, root, write_claimed


def _key():
    value = getattr(settings, "WATCHALOT_OPERATIONS_HMAC_KEY", "")
    if not isinstance(value, str) or len(value) < 48: raise ImproperlyConfigured("Operations authentication is unavailable.")
    return value.encode()


def _entry(base, path):
    try:
        before = os.lstat(path)
        if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
            raise ValueError
        resolved = path.resolve(strict=True)
        relative = resolved.relative_to(base.resolve(strict=True)).as_posix()
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        after = os.lstat(path)
        if (before.st_mtime_ns, before.st_size, before.st_ino) != (after.st_mtime_ns, after.st_size, after.st_ino):
            raise ValueError
        return {"name": relative, "size": after.st_size, "sha256": digest.hexdigest()}
    except Exception as error:
        raise ImproperlyConfigured("Media manifest cannot proceed.") from error


def _entries(base):
    try:
        paths = sorted(base.rglob("*"))
        entries = []
        for path in paths:
            mode = os.lstat(path).st_mode
            if stat.S_ISLNK(mode):
                raise ValueError
            if stat.S_ISREG(mode):
                entries.append(_entry(base, path))
            elif not stat.S_ISDIR(mode):
                raise ValueError
        # A second enumeration detects additions/removals while hashing.
        after = sorted(path.relative_to(base).as_posix() for path in base.rglob("*"))
        before = sorted(path.relative_to(base).as_posix() for path in paths)
        if before != after:
            raise ValueError
        return sorted(entries, key=lambda item: item["name"])
    except Exception as error:
        raise ImproperlyConfigured("Media manifest cannot proceed.") from error


def build(name):
    media, artifacts = root("MEDIA_ROOT"), root("WATCHALOT_BACKUP_ROOT"); target = child(artifacts, basename(name, ".media.manifest.json"))
    ownership = None
    try:
        ownership = claim(target)
        entries = _entries(media)
        body = {"entries": entries}; encoded = json.dumps(body, separators=(",", ":"), sort_keys=True).encode(); signed = {**body, "hmac": hmac.new(_key(), encoded, hashlib.sha256).hexdigest()}
        write_claimed(ownership, json.dumps(signed, separators=(",", ":"), sort_keys=True).encode())
        release(ownership)
    except Exception as error:
        if ownership is not None: abandon(ownership, final=True)
        raise ImproperlyConfigured("Media manifest cannot proceed.") from error
    return target.name


def verify(name):
    media, artifacts = root("MEDIA_ROOT"), root("WATCHALOT_BACKUP_ROOT"); target = child(artifacts, basename(name, ".media.manifest.json"))
    try:
        data = json.loads(target.read_text(encoding="utf-8")); body = {"entries": data["entries"]}; encoded = json.dumps(body, separators=(",", ":"), sort_keys=True).encode()
        if not hmac.compare_digest(data["hmac"], hmac.new(_key(), encoded, hashlib.sha256).hexdigest()): raise ValueError
        if not isinstance(data["entries"], list) or len({item.get("name") for item in data["entries"] if isinstance(item, dict)}) != len(data["entries"]):
            raise ValueError
        if _entries(media) != sorted(data["entries"], key=lambda item: item["name"]):
            raise ValueError
    except Exception as error:
        raise ImproperlyConfigured("Media manifest verification failed.") from error
    return True
