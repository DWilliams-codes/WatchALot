"""Non-disclosing persistent-state readiness checks for the closed beta."""

import os
from pathlib import Path

from django.conf import settings


def persistent_paths_ready():
    database = Path(settings.DATABASES["default"]["NAME"])
    media = Path(settings.MEDIA_ROOT)
    lock = Path(settings.WATCHALOT_SINGLE_INSTANCE_LOCK_PATH)
    return (
        database.is_file()
        and database.parent.is_dir()
        and os.access(database.parent, os.W_OK)
        and media.is_dir()
        and os.access(media, os.W_OK)
        and lock.parent.is_dir()
        and os.access(lock.parent, os.W_OK)
    )
