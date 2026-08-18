"""Best-effort single-process lock for the bounded SQLite closed beta."""
import atexit
import os
import sys
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from .operations.paths import configured_path

_lock_path=None
OPERATIONS_COMMANDS={"backup_sqlite","rehearse_sqlite_restore","build_media_manifest","verify_media_manifest","operations_status"}

def management_entrypoint():
    """Only the repository's real management entrypoint may bypass the lock."""
    try:
        expected = (Path(settings.BASE_DIR) / "backend" / "manage.py").resolve(strict=False)
        return len(sys.argv) > 1 and Path(sys.argv[0]).resolve(strict=False) == expected
    except Exception:
        return False

def operations_command():
    return management_entrypoint() and sys.argv[1] in OPERATIONS_COMMANDS

def preflight_command():
    """Preflight inspects persistence only; it must not create its lock path."""
    return management_entrypoint() and sys.argv[1]=="production_preflight"

def enforce():
    global _lock_path
    if getattr(settings,"WATCHALOT_MODE","demo")!="production" or _lock_path or operations_command():
        return
    path=configured_path(settings.WATCHALOT_SINGLE_INSTANCE_LOCK_PATH)
    if preflight_command():
        if not path.parent.is_dir():
            raise ImproperlyConfigured("Closed beta persistent lock path is unavailable.")
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError as error:
        raise ImproperlyConfigured("Closed beta permits one application instance.") from error
    os.write(fd,str(os.getpid()).encode());os.close(fd);_lock_path=path
    atexit.register(release)

def release():
    global _lock_path
    if _lock_path:
        _lock_path.unlink(missing_ok=True);_lock_path=None
