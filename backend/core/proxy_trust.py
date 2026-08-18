"""Constrain proxy TLS headers to an explicitly configured network boundary."""

from ipaddress import ip_address

from django.conf import settings


class TrustedProxyHeaderMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "WATCHALOT_TRUST_PROXY_SSL", False):
            try:
                trusted = any(ip_address(request.META.get("REMOTE_ADDR", "")) in network for network in settings.WATCHALOT_TRUSTED_PROXY_NETWORKS)
            except ValueError:
                trusted = False
            if not trusted:
                request.META.pop("HTTP_X_FORWARDED_PROTO", None)
        return self.get_response(request)
