from django.views.decorators.http import require_GET
from django.db import connection
from django.conf import settings
from core.feature_flags import capabilities, production
from core.readiness import persistent_paths_ready
from core.responses import data

SAFETY_MESSAGE = "Local demo only. Transactions are non-binding. No funds move. Identity, watch authentication, valuation, shipping, external-market, email, push, and AI providers are disabled."
@require_GET
def meta(request):
    if production():
        return data({"mode":"closed_beta","non_binding":True,"funds_move":False,"message":"Closed beta. Marketplace, search results, uploads, and external capabilities are disabled.","capabilities":capabilities()})
    return data({"mode": "demo", "non_binding": True, "funds_move": False, "message": SAFETY_MESSAGE,"capabilities":capabilities()})
@require_GET
def live(request): return data({"status":"live"})
@require_GET
def ready(request):
    try:
        connection.ensure_connection()
        if production() and not persistent_paths_ready():
            return data({"status":"not_ready"},503)
    except Exception:
        return data({"status":"not_ready"},503)
    return data({"status":"ready","mode":getattr(settings,"WATCHALOT_MODE","demo")})
