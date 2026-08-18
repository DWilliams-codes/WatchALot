import hashlib
import json
from django.db import transaction
from core.models import IdempotencyRecord, Profile
class IdempotencyKeyRequired(ValueError): pass
class IdempotencyConflict(ValueError): pass
def digest(operation, payload): return hashlib.sha256(json.dumps({"operation":operation,"payload":payload}, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
def lookup(profile, operation, key, payload):
    record = IdempotencyRecord.objects.filter(profile=profile, operation=operation, key=key).first()
    if record and record.request_hash != digest(operation,payload): raise IdempotencyConflict("Idempotency key conflicts")
    return record
def require_key(request):
    key = request.headers.get("Idempotency-Key", "").strip()
    if not key or len(key) > 128:
        raise IdempotencyKeyRequired("An Idempotency-Key is required.")
    return key
@transaction.atomic
def execute(profile, operation, key, payload, producer):
    # SQLite cannot provide fine-grained row locks. Locking the caller's profile
    # still serializes same-actor mutations on databases that support it, and
    # keeps the record lookup and producer in one transaction.
    Profile.objects.select_for_update().get(pk=profile.pk)
    record = IdempotencyRecord.objects.select_for_update().filter(profile=profile, operation=operation, key=key).first()
    request_hash = digest(operation,payload)
    if record:
        if record.request_hash != request_hash: raise IdempotencyConflict("Idempotency key conflicts")
        return record.status_code, record.response
    status, response = producer()
    IdempotencyRecord.objects.create(profile=profile, operation=operation, key=key, request_hash=request_hash, status_code=status, response=response)
    return status, response
