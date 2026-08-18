"""Django system checks for the fail-closed production profile."""

from django.conf import settings
from django.core.checks import Error, register, Tags


@register(Tags.security)
def closed_beta_settings(app_configs, **kwargs):
    if getattr(settings, "WATCHALOT_MODE", "demo") != "production":
        return []
    errors = []
    if settings.DEBUG:
        errors.append(Error("Closed beta requires DEBUG=False.", id="watchalot.E001"))
    if not settings.ALLOWED_HOSTS or any("*" in host or host.startswith(".") for host in settings.ALLOWED_HOSTS):
        errors.append(Error("Closed beta requires explicit allowed hosts.", id="watchalot.E002"))
    if getattr(settings, "ADMIN_ENABLED", True):
        errors.append(Error("Closed beta admin must be disabled by default.", id="watchalot.E003"))
    if not getattr(settings, "WATCHALOT_SINGLE_INSTANCE_LOCK_PATH", None):
        errors.append(Error("Closed beta requires a single-instance lock path.", id="watchalot.E004"))
    if not getattr(settings, "WATCHALOT_THROTTLE_HMAC_KEY", None):
        errors.append(Error("Closed beta requires a dedicated throttle HMAC key.", id="watchalot.E005"))
    if getattr(settings, "WATCHALOT_TRUST_PROXY_SSL", False) and not getattr(settings, "WATCHALOT_TRUSTED_PROXY_NETWORKS", ()):
        errors.append(Error("Closed beta proxy TLS trust requires an explicit proxy network.", id="watchalot.E006"))
    return errors
