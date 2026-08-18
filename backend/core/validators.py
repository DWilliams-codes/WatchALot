import uuid
from django.core.exceptions import ValidationError

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGES = {"jpeg", "png", "webp"}

def image_kind(upload):
    signature = upload.read(16)
    upload.seek(0)
    if signature.startswith(b"\xff\xd8\xff"): return "jpeg"
    if signature.startswith(b"\x89PNG\r\n\x1a\n"): return "png"
    if signature.startswith(b"RIFF") and signature[8:12] == b"WEBP": return "webp"
    return None

def validate_photo(upload):
    kind = image_kind(upload)
    if upload.size > MAX_UPLOAD_BYTES or kind not in ALLOWED_IMAGES:
        raise ValidationError("Use a JPEG, PNG, or WebP image up to 5 MiB.")
    upload.name = f"{uuid.uuid4()}.{kind}"
    return upload
