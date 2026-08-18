"""Closed-beta production settings: explicit, persistent, and fail closed."""

import os

from .settings import *  # noqa: F403
from . import env
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
WATCHALOT_MODE = "production"
WATCHALOT_PRODUCTION = True
SECRET_KEY = env.strong_secret("WATCHALOT_SECRET_KEY")
WATCHALOT_THROTTLE_HMAC_KEY = env.strong_secret("WATCHALOT_THROTTLE_HMAC_KEY")
WATCHALOT_OPERATIONS_HMAC_KEY = env.strong_secret("WATCHALOT_OPERATIONS_HMAC_KEY")
ALLOWED_HOSTS = env.csv("WATCHALOT_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env.csv("WATCHALOT_CSRF_TRUSTED_ORIGINS", https=True)
WATCHALOT_ORIGINAL_DATABASE_PATH = env.required("WATCHALOT_DATABASE_PATH")
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": env.persistent_path("WATCHALOT_DATABASE_PATH", BASE_DIR)}}  # noqa: F405
MEDIA_ROOT = env.persistent_path("WATCHALOT_MEDIA_ROOT", BASE_DIR)  # noqa: F405
MEDIA_URL = "/private-media/"
ADMIN_ENABLED = False
WATCHALOT_SINGLE_INSTANCE_LOCK_PATH = env.persistent_path("WATCHALOT_INSTANCE_LOCK_PATH", BASE_DIR)
WATCHALOT_BACKUP_ROOT = env.persistent_path("WATCHALOT_BACKUP_ROOT", BASE_DIR)
WATCHALOT_REHEARSAL_ROOT = env.persistent_path("WATCHALOT_REHEARSAL_ROOT", BASE_DIR)
WATCHALOT_OPERATIONS_MEDIA_MANIFEST = os.environ.get("WATCHALOT_OPERATIONS_MEDIA_MANIFEST", "").strip()
if WATCHALOT_BACKUP_ROOT == WATCHALOT_REHEARSAL_ROOT:
    raise ImproperlyConfigured("Operations roots must be distinct.")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SECURE_SSL_REDIRECT = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
SECURE_HSTS_SECONDS = 31_536_000 if env.boolean("WATCHALOT_ENABLE_HSTS", False) else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = bool(SECURE_HSTS_SECONDS)
SECURE_HSTS_PRELOAD = False
WATCHALOT_TRUST_PROXY_SSL = env.boolean("WATCHALOT_TRUST_PROXY_SSL", False)
WATCHALOT_TRUSTED_PROXY_NETWORKS = env.networks("WATCHALOT_TRUSTED_PROXY_NETWORKS") if WATCHALOT_TRUST_PROXY_SSL else ()
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if WATCHALOT_TRUST_PROXY_SSL else None
_base_middleware = [item for item in MIDDLEWARE if item != "django.middleware.security.SecurityMiddleware"]  # noqa: F405
MIDDLEWARE = ["core.observability.ObservabilityMiddleware", "core.proxy_trust.TrustedProxyHeaderMiddleware", "django.middleware.security.SecurityMiddleware", "core.feature_flags.ProductionCapabilityMiddleware", *[item for item in _base_middleware if item != "core.observability.ObservabilityMiddleware"]]
LOGGING = {"version": 1, "disable_existing_loggers": True, "handlers": {"null": {"class": "logging.NullHandler"}}, "root": {"handlers": ["null"], "level": "ERROR"}, "loggers": {"django": {"handlers": ["null"], "level": "ERROR", "propagate": False}, "django.request": {"handlers": ["null"], "level": "ERROR", "propagate": False}}}
