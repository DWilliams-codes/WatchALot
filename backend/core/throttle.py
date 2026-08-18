"""Local in-memory throttle plus closed-beta database throttle."""

import hmac
import time
from hashlib import sha256

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.db import IntegrityError, OperationalError, transaction
from django.utils import timezone

from core.models import ThrottleBucket
from core.responses import error


LIMITS = {"auth": 10, "offers": 20, "reports": 10}


def _key_digest(request, scope):
    key = getattr(settings, "WATCHALOT_THROTTLE_HMAC_KEY", "")
    if not key:
        raise ImproperlyConfigured("Closed beta requires a dedicated throttle HMAC key.")
    identity = request.META.get("REMOTE_ADDR", "")
    return hmac.new(key.encode(), f"{scope}:{identity}".encode(), sha256).hexdigest()


def _production_limited(request, scope):
    now = timezone.now()
    start = now.replace(second=0, microsecond=0)
    digest = _key_digest(request, scope)
    bucket = None
    for _ in range(8):
        try:
            with transaction.atomic():
                bucket = ThrottleBucket.objects.select_for_update().filter(scope=scope, key_digest=digest, window_started=start).first()
                if bucket is None:
                    bucket = ThrottleBucket.objects.create(scope=scope, key_digest=digest, window_started=start, count=0)
                bucket.count += 1
                bucket.save(update_fields=["count"])
                break
        except (IntegrityError, OperationalError):
            time.sleep(0.02)
            continue
    if bucket is None:
        return error("throttled", "Please wait before trying again.", 429)
    return error("throttled", "Please wait before trying again.", 429) if bucket.count > LIMITS.get(scope, 20) else None


def limited(request, scope, limit=12, seconds=60):
    if getattr(settings, "WATCHALOT_MODE", "demo") == "production":
        return _production_limited(request, scope)
    identity = request.user.pk if request.user.is_authenticated else request.META.get("REMOTE_ADDR", "local")
    key = f"watchalot-demo:{scope}:{identity}"
    count = cache.get(key, 0) + 1
    cache.set(key, count, seconds)
    return error("rate_limited", "Try again shortly in this local demo.", 429) if count > limit else None
