"""Application-owned closed-beta capability boundary."""

from django.conf import settings
from core.responses import error


def production():
    return getattr(settings, "WATCHALOT_MODE", "demo") == "production"


def capabilities():
    closed = production()
    return {
        "community": True,
        "collections": True,
        "publicRegistration": not closed,
        "betaInviteRegistration": closed,
        "marketplace": not closed,
        "searchResults": not closed,
        "photoUpload": not closed,
        "payments": False,
        "kyc": False,
        "watchAuthentication": False,
        "valuation": False,
        "externalMarket": False,
        "outboundNotifications": False,
    }


class ProductionCapabilityMiddleware:
    """Deny closed-beta capabilities before any direct API handler executes."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not production() or not request.path.startswith("/api/v1/"):
            return self.get_response(request)
        suffix = request.path.removeprefix("/api/v1/")
        blocked = suffix == "search" or suffix.startswith(("listings", "offers", "transactions"))
        upload = suffix.startswith("watches/") and suffix.endswith("/photos") and request.method == "POST"
        if blocked or upload:
            return error("capability_disabled", "This capability is disabled for the closed beta.", 403)
        return self.get_response(request)
