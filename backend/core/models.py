import hashlib
import uuid
from django.core.exceptions import ValidationError
from django.conf import settings
from django.db import models
from django.db.models import Q

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    username = models.CharField(max_length=30, unique=True)
    bio = models.CharField(max_length=300, blank=True)
    city_state = models.CharField(max_length=80, blank=True)
    # Retained only for migration compatibility; policies use the two explicit
    # visibility fields below.
    is_private = models.BooleanField(default=False)
    age_attested_at = models.DateTimeField(null=True, blank=True)
    visibility = models.CharField(max_length=12, default="PUBLIC")
    profile_visibility = models.CharField(max_length=12, default="PUBLIC")
    collection_visibility = models.CharField(max_length=12, default="PUBLIC")

class Follow(models.Model):
    PENDING, ACCEPTED, DECLINED = "PENDING", "ACCEPTED", "DECLINED"
    from_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="following_edges")
    to_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="follower_edges")
    status = models.CharField(max_length=10, default=PENDING)
    class Meta: constraints = [models.UniqueConstraint(fields=["from_profile", "to_profile"], name="unique_follow"), models.CheckConstraint(condition=~Q(from_profile=models.F("to_profile")), name="no_self_follow")]

class Post(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    body = models.CharField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
class PostLike(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    class Meta: constraints = [models.UniqueConstraint(fields=["post", "profile"], name="unique_like")]
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    body = models.CharField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

class WatchItem(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    brand = models.CharField(max_length=80)
    model = models.CharField(max_length=120)
    reference = models.CharField(max_length=80, blank=True)
    box = models.BooleanField(default=False)
    papers = models.BooleanField(default=False)
    is_visible = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    condition = models.CharField(max_length=20, default="GOOD")
    notes = models.CharField(max_length=1000, blank=True)
    sale_status = models.CharField(max_length=20, default="NOT_LISTED")
    owner_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    ownership_disclosure = models.CharField(max_length=500, blank=True)
class WatchPhoto(models.Model):
    watch = models.ForeignKey(WatchItem, on_delete=models.CASCADE, related_name="photos")
    file = models.FileField(upload_to="watch_photos/")
    created_at = models.DateTimeField(auto_now_add=True)

class Listing(models.Model):
    ACTIVE, UNDER_CONTRACT, CLOSED = "ACTIVE", "UNDER_CONTRACT", "CLOSED"
    watch = models.OneToOneField(WatchItem, on_delete=models.CASCADE)
    seller = models.ForeignKey(Profile, on_delete=models.CASCADE)
    asking_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default=ACTIVE)
    condition_disclosure = models.CharField(max_length=500, blank=True)
    aftermarket_disclosure = models.CharField(max_length=500, blank=True)
    class Meta: constraints = [models.CheckConstraint(condition=Q(asking_price__gt=0), name="positive_listing_price")]
class Offer(models.Model):
    PENDING, ACCEPTED, DECLINED, COUNTERED, EXPIRED = "PENDING", "ACCEPTED", "DECLINED", "COUNTERED", "EXPIRED"
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    buyer = models.ForeignKey(Profile, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=12, default=PENDING)
    expires_at = models.DateTimeField()
    counter_to = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL)
    message = models.CharField(max_length=500, blank=True)
    proposer = models.ForeignKey(Profile, null=True, on_delete=models.CASCADE, related_name="proposed_offers")
    recipient = models.ForeignKey(Profile, null=True, on_delete=models.CASCADE, related_name="received_offers")
    direction = models.CharField(max_length=20, default="BUYER_TO_SELLER")
    class Meta: constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="positive_offer_price")]
class MarketplaceTransaction(models.Model):
    PAYMENT_PENDING_DEMO, FUNDS_CONFIRMED_DEMO, SHIPPED_DEMO, INSPECTION_DEMO, COMPLETED_DEMO, DISPUTED_DEMO, CANCELLED_ADMIN = ("PAYMENT_PENDING_DEMO", "FUNDS_CONFIRMED_DEMO", "SHIPPED_DEMO", "INSPECTION_DEMO", "COMPLETED_DEMO", "DISPUTED_DEMO", "CANCELLED_ADMIN")
    listing = models.OneToOneField(Listing, on_delete=models.PROTECT)
    buyer = models.ForeignKey(Profile, on_delete=models.PROTECT, related_name="purchases")
    seller = models.ForeignKey(Profile, on_delete=models.PROTECT, related_name="sales")
    offer_snapshot = models.JSONField()
    listing_snapshot = models.JSONField()
    status = models.CharField(max_length=24, default=PAYMENT_PENDING_DEMO)
    delivered_at = models.DateTimeField(null=True, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True)
    inspection_deadline = models.DateTimeField(null=True, blank=True)
    provider_result = models.JSONField(default=dict)
class Review(models.Model):
    transaction = models.ForeignKey(MarketplaceTransaction, on_delete=models.CASCADE)
    author = models.ForeignKey(Profile, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    body = models.CharField(max_length=1000)
    reviewee = models.ForeignKey(Profile, null=True, on_delete=models.CASCADE, related_name="received_reviews")
    class Meta: constraints = [models.UniqueConstraint(fields=["transaction", "author"], name="unique_review"), models.CheckConstraint(condition=Q(rating__gte=1) & Q(rating__lte=5), name="rating_bounds")]
class Notification(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    kind = models.CharField(max_length=50)
    body = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
class Report(models.Model):
    reporter = models.ForeignKey(Profile, on_delete=models.CASCADE)
    reason = models.CharField(max_length=100)
    details = models.CharField(max_length=1500, blank=True)
    target_type = models.CharField(max_length=40, blank=True)
    target_id = models.CharField(max_length=60, blank=True)
    category = models.CharField(max_length=60, default="OTHER")
    status = models.CharField(max_length=20, default="OPEN")
    resolution = models.CharField(max_length=1000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
class AuditEventQuerySet(models.QuerySet):
    def delete(self):
        raise ValidationError("Audit events are append-only.")
    def update(self, **kwargs):
        raise ValidationError("Audit events are append-only.")
    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError("Audit events are append-only.")

class AuditEvent(models.Model):
    objects = AuditEventQuerySet.as_manager()
    actor = models.ForeignKey(Profile, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=100)
    target_type = models.CharField(max_length=60)
    target_id = models.CharField(max_length=60)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if self.pk: raise ValidationError("Audit events are append-only.")
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise ValidationError("Audit events are append-only.")
class IdempotencyRecord(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    key = models.CharField(max_length=128)
    operation = models.CharField(max_length=160, default="legacy")
    request_hash = models.CharField(max_length=64)
    status_code = models.PositiveSmallIntegerField()
    response = models.JSONField()
    class Meta: constraints = [models.UniqueConstraint(fields=["profile", "operation", "key"], name="unique_idempotency_operation_key")]

class BetaInvite(models.Model):
    token_digest = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ThrottleBucket(models.Model):
    scope = models.CharField(max_length=40)
    key_digest = models.CharField(max_length=64)
    window_started = models.DateTimeField()
    count = models.PositiveIntegerField(default=0)
    class Meta: constraints = [models.UniqueConstraint(fields=["scope", "key_digest", "window_started"], name="unique_throttle_bucket")]
