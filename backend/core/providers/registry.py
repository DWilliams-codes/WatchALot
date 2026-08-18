from django.core.exceptions import ImproperlyConfigured
from core.feature_flags import production
from .demo import DemoOnlyProvider

def get_registry(mode="demo"):
    if production() or mode != "demo":
        raise ImproperlyConfigured("Only local demo providers are available")
    return {name: DemoOnlyProvider() for name in ("payment","shipping","identity","identification","valuation","watch_authentication","external_market","outbound_notification")}
