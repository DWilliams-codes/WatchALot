from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from core.models import AuditEvent, Listing, MarketplaceTransaction, Notification, Offer

def expire(offer):
    if offer.status == Offer.PENDING and offer.expires_at <= timezone.now():
        offer.status = Offer.EXPIRED
        offer.save(update_fields=["status"])
    return offer

@transaction.atomic
def accept(offer, actor):
    offer = Offer.objects.select_for_update().select_related("listing").get(pk=offer.pk)
    expire(offer)
    if (offer.recipient_id or offer.listing.seller_id) != actor.id or offer.status != Offer.PENDING:
        raise ValueError("Offer cannot be accepted")
    offer.status = Offer.ACCEPTED
    offer.save(update_fields=["status"])
    listing = Listing.objects.select_for_update().get(pk=offer.listing_id)
    listing.status = Listing.UNDER_CONTRACT
    listing.save(update_fields=["status"])
    Offer.objects.filter(listing=listing, status=Offer.PENDING).exclude(pk=offer.pk).update(status=Offer.DECLINED)
    buyer=(offer.proposer or offer.buyer) if (offer.proposer_id or offer.buyer_id) != listing.seller_id else offer.recipient
    item = MarketplaceTransaction.objects.create(listing=listing, buyer=buyer, seller=listing.seller, offer_snapshot={"offer_id":offer.id,"amount": str(offer.amount), "message": offer.message}, listing_snapshot={"asking_price": str(listing.asking_price), "condition": listing.condition_disclosure, "aftermarket": listing.aftermarket_disclosure})
    Notification.objects.create(profile=buyer, kind="offer_accepted", body="Your local demo offer was accepted.")
    Notification.objects.create(profile=listing.seller, kind="transaction_created", body="A non-binding demo transaction was created.")
    AuditEvent.objects.create(actor=actor, action="offer_accepted", target_type="Offer", target_id=str(offer.id))
    return item

@transaction.atomic
def decline(offer, actor):
    offer=Offer.objects.select_for_update().select_related("listing", "proposer", "buyer").get(pk=offer.pk)
    expire(offer)
    if (offer.recipient_id or offer.listing.seller_id) != actor.id or offer.status != Offer.PENDING:
        raise ValueError("Offer cannot be declined")
    offer.status=Offer.DECLINED
    offer.save(update_fields=["status"])
    recipient=offer.proposer or offer.buyer
    Notification.objects.create(profile=recipient,kind="offer_declined",body="Your local demo offer was declined.")
    AuditEvent.objects.create(actor=actor,action="offer_declined",target_type="Offer",target_id=str(offer.id))
    return offer

@transaction.atomic
def counter(offer, actor, amount, message=""):
    offer = Offer.objects.select_for_update().select_related("listing", "buyer").get(pk=offer.pk)
    expire(offer)
    if (offer.recipient_id or offer.listing.seller_id) != actor.id or offer.status != Offer.PENDING:
        raise ValueError("Offer cannot be countered")
    offer.status = Offer.COUNTERED
    offer.save(update_fields=["status"])
    result = Offer.objects.create(
        listing=offer.listing, buyer=offer.buyer, amount=amount,
        message=message[:500], counter_to=offer,
        proposer=actor, recipient=offer.proposer or offer.buyer,
        direction="SELLER_TO_BUYER" if actor.id == offer.listing.seller_id else "BUYER_TO_SELLER",
        expires_at=timezone.now() + timedelta(hours=24),
    )
    Notification.objects.create(profile=result.recipient, kind="counter_offer", body="You received a local demo counteroffer.")
    AuditEvent.objects.create(actor=actor, action="offer_countered", target_type="Offer", target_id=str(result.id))
    return result
