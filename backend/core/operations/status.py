"""Fixed-shape, non-disclosing operations status."""

from django.conf import settings

from core.readiness import persistent_paths_ready

from .media_manifest import verify
from .paths import basename, root, roots
from .sqlite_backup import _key, validate_database


def status():
    mode = "production" if getattr(settings, "WATCHALOT_MODE", "demo") == "production" else "demo"
    value = {"mode": mode, "backup": "unavailable", "media": "unavailable", "restore": "unavailable"}
    try:
        roots()
        root("MEDIA_ROOT")
        if not persistent_paths_ready():
            return value
        _key()
        validate_database(settings.DATABASES["default"]["NAME"])
        value["backup"] = "ready"
        value["restore"] = "rehearsal_only"
        manifest = getattr(settings, "WATCHALOT_OPERATIONS_MEDIA_MANIFEST", "")
        basename(manifest, ".media.manifest.json")
        verify(manifest)
        value["media"] = "ready"
        return value
    except Exception:
        return value
