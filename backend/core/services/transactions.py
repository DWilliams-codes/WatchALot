from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from core.models import AuditEvent, MarketplaceTransaction
from core.models import Notification
from core.providers.registry import get_registry
from core.feature_flags import production
from django.core.exceptions import ImproperlyConfigured

TRANSITIONS = {
 ("PAYMENT_PENDING_DEMO", "demo-payment-confirm"): ("FUNDS_CONFIRMED_DEMO", "buyer"),
 ("FUNDS_CONFIRMED_DEMO", "mark-shipped"): ("SHIPPED_DEMO", "seller"),
 ("SHIPPED_DEMO", "demo-delivery-confirm"): ("INSPECTION_DEMO", "buyer"),
 ("INSPECTION_DEMO", "complete"): ("COMPLETED_DEMO", "buyer"),
}
@transaction.atomic
def transition(item, action, actor, tracking_number=""):
    if production():
        raise ImproperlyConfigured("Closed beta disables transaction services and demo providers.")
    item = MarketplaceTransaction.objects.select_for_update().get(pk=item.pk)
    if action == "dispute" and item.status not in {"COMPLETED_DEMO", "DISPUTED_DEMO", "CANCELLED_ADMIN"} and actor in {item.buyer, item.seller}: target = "DISPUTED_DEMO"
    elif action == "cancel-admin" and actor.user.is_staff and item.status not in {"COMPLETED_DEMO", "DISPUTED_DEMO", "CANCELLED_ADMIN"}: target = "CANCELLED_ADMIN"
    else:
        rule = TRANSITIONS.get((item.status, action))
        target = rule[0] if rule and getattr(item, rule[1]) == actor else None
        if target == "COMPLETED_DEMO" and not item.inspection_deadline: target = None
    if target is None:
        raise ValueError("Invalid demo transaction transition")
    providers = get_registry("demo")
    if action == "demo-payment-confirm":
        item.provider_result={"payment":providers["payment"].confirm_demo(transaction_id=item.id)}
    if action == "demo-delivery-confirm":
        item.provider_result={**item.provider_result,"shipping":providers["shipping"].confirm_signed_delivery_demo(transaction_id=item.id)}
    if action == "mark-shipped":
        if not tracking_number.strip(): raise ValueError("Tracking is required for demo shipping")
        item.tracking_number=tracking_number.strip()[:100]
    item.status = target
    if target == "INSPECTION_DEMO":
        item.delivered_at = timezone.now(); item.inspection_deadline = item.delivered_at + timedelta(hours=48)
    item.save()
    recipient = item.seller if actor == item.buyer else item.buyer
    Notification.objects.create(profile=recipient, kind="transaction_" + target.lower(), body="Demo transaction status changed to " + target + ".")
    AuditEvent.objects.create(actor=actor, action="transaction_" + action, target_type="MarketplaceTransaction", target_id=str(item.id))
    return item

@transaction.atomic
def complete_due_inspection(item):
    if production():
        raise ImproperlyConfigured("Closed beta disables transaction services and demo providers.")
    item=MarketplaceTransaction.objects.select_for_update().get(pk=item.pk)
    if item.status=="INSPECTION_DEMO" and item.inspection_deadline and item.inspection_deadline <= timezone.now():
        item.status="COMPLETED_DEMO"; item.save(update_fields=["status"])
        AuditEvent.objects.create(actor=None, action="inspection_auto_completed", target_type="MarketplaceTransaction", target_id=str(item.id))
        Notification.objects.create(profile=item.buyer,kind="inspection_auto_completed",body="Your local demo inspection period completed automatically.")
        Notification.objects.create(profile=item.seller,kind="inspection_auto_completed",body="Your local demo inspection period completed automatically.")
        return item
    raise ValueError("Inspection is not due")
