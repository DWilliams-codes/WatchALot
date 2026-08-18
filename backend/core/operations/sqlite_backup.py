"""Authenticated SQLite backup and isolated restore rehearsal helpers."""

import hashlib
import hmac
import json
import os
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db.migrations.loader import MigrationLoader

from .paths import abandon, basename, claim, child, configured_path, publish, release, roots, write_claimed


def _key():
    key = getattr(settings, "WATCHALOT_OPERATIONS_HMAC_KEY", "")
    if not isinstance(key, str) or len(key) < 48:
        raise ImproperlyConfigured("Operations authentication is unavailable.")
    return key.encode()


def _digest(path):
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def _manifest(name, digest):
    body = {"artifact": name, "sha256": digest}
    encoded = json.dumps(body, separators=(",", ":"), sort_keys=True).encode()
    return json.dumps({**body, "hmac": hmac.new(_key(), encoded, hashlib.sha256).hexdigest()}, separators=(",", ":"), sort_keys=True).encode()


def _verify_manifest(path, name):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        body = {"artifact": data["artifact"], "sha256": data["sha256"]}
        encoded = json.dumps(body, separators=(",", ":"), sort_keys=True).encode()
        valid = data["artifact"] == name and hmac.compare_digest(data["hmac"], hmac.new(_key(), encoded, hashlib.sha256).hexdigest())
        if not valid:
            raise ValueError
        return data["sha256"]
    except Exception as error:
        raise ImproperlyConfigured("Operations artifact verification failed.") from error


def _validate(connection):
    try:
        if connection.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError
        if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError
        applied = set(connection.execute("SELECT app, name FROM django_migrations").fetchall())
        leaves = set(MigrationLoader(None, ignore_no_migrations=True).graph.leaf_nodes())
        if not leaves.issubset(applied):
            raise ValueError
    except Exception as error:
        raise ImproperlyConfigured("Operations database verification failed.") from error


def validate_database(path):
    """Check a configured SQLite file without changing it or disclosing why."""
    try:
        path = configured_path(path)
    except Exception as error:
        raise ImproperlyConfigured("Operations database verification failed.") from error
    if not os.path.lexists(path) or not path.is_file() or os.path.islink(path):
        raise ImproperlyConfigured("Operations database verification failed.")
    try:
        connection = sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)
        try:
            _validate(connection)
        finally:
            connection.close()
    except Exception as error:
        raise ImproperlyConfigured("Operations database verification failed.") from error


def _fsync_database(path):
    with path.open("r+b") as handle:
        handle.flush()
        os.fsync(handle.fileno())


def backup(name):
    backup_root, _ = roots(); artifact = child(backup_root, basename(name, ".sqlite3")); manifest = child(backup_root, basename(name, ".sqlite3.manifest.json"))
    source = Path(settings.DATABASES["default"]["NAME"])
    if not source.is_file() or os.path.islink(source):
        raise ImproperlyConfigured("Operations backup cannot proceed.")
    artifact_owner = manifest_owner = None
    try:
        artifact_owner = claim(artifact)
        manifest_owner = claim(manifest)
        temporary = artifact_owner[1]
        source_connection = target_connection = None
        source_connection = sqlite3.connect(f"file:{source.resolve().as_posix()}?mode=ro", uri=True)
        target_connection = sqlite3.connect(temporary)
        try:
            _validate(source_connection)
            source_connection.backup(target_connection)
            target_connection.commit()
            _validate(target_connection)
        finally:
            if target_connection is not None: target_connection.close()
            if source_connection is not None: source_connection.close()
        _fsync_database(temporary)
        publish(artifact_owner)
        write_claimed(manifest_owner, _manifest(artifact.name, _digest(artifact)))
        release(manifest_owner)
        release(artifact_owner)
    except Exception as error:
        if manifest_owner is not None: abandon(manifest_owner, final=True)
        if artifact_owner is not None: abandon(artifact_owner, final=True)
        raise ImproperlyConfigured("Operations backup cannot proceed.") from error
    return artifact.name


def rehearse(name, target_name):
    backup_root, rehearsal_root = roots(); source = child(backup_root, basename(name, ".sqlite3")); manifest = child(backup_root, basename(name, ".sqlite3.manifest.json")); target = child(rehearsal_root, basename(target_name, ".sqlite3"))
    live = Path(settings.DATABASES["default"]["NAME"]).resolve()
    if not source.is_file() or os.path.islink(source) or target.resolve(strict=False) == live or _verify_manifest(manifest, source.name) != _digest(source):
        raise ImproperlyConfigured("Operations restore rehearsal cannot proceed.")
    ownership = None
    try:
        ownership = claim(target)
        temporary = ownership[1]
        source_connection = target_connection = None
        source_connection = sqlite3.connect(f"file:{source.resolve().as_posix()}?mode=ro", uri=True)
        target_connection = sqlite3.connect(temporary)
        try:
            _validate(source_connection)
            source_connection.backup(target_connection)
            target_connection.commit()
            _validate(target_connection)
        finally:
            if target_connection is not None: target_connection.close()
            if source_connection is not None: source_connection.close()
        _fsync_database(temporary)
        publish(ownership)
        release(ownership)
    except Exception as error:
        if ownership is not None: abandon(ownership, final=True)
        raise ImproperlyConfigured("Operations restore rehearsal cannot proceed.") from error
    return target.name
