"""Row-locked local-demo listing creation."""
from django.db import IntegrityError, transaction
from core.models import Listing, WatchItem


class ListingExists(ValueError):
    """An owned watch has one listing at most."""


@transaction.atomic
def create(profile, watch_id, asking_price, condition_disclosure="", aftermarket_disclosure=""):
    watch=WatchItem.objects.select_for_update().filter(pk=watch_id,profile=profile).first()
    if watch is None:
        raise ValueError("A watch you own is required.")
    if Listing.objects.filter(watch=watch).exists():
        raise ListingExists("This watch already has a local demo listing.")
    try:
        # A nested savepoint lets a unique-constraint race become a safe domain
        # result instead of leaving the enclosing idempotency transaction broken.
        with transaction.atomic():
            return Listing.objects.create(watch=watch,seller=profile,asking_price=asking_price,condition_disclosure=condition_disclosure[:500],aftermarket_disclosure=aftermarket_disclosure[:500])
    except IntegrityError as exc:
        if Listing.objects.filter(watch_id=watch.id).exists():
            raise ListingExists("This watch already has a local demo listing.") from exc
        raise
