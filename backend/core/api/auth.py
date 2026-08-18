import hashlib
import json
import time

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.middleware.csrf import get_token, rotate_token
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from core.feature_flags import production
from core.models import BetaInvite, Profile
from core.responses import data, error
from core.throttle import limited


@require_http_methods(["GET"])
def csrf(request):
    return data({"csrfToken": get_token(request)})


@require_http_methods(["GET"])
def session(request):
    return data({"authenticated": request.user.is_authenticated, "username": request.user.username if request.user.is_authenticated else None, "csrfToken": get_token(request)})


def _validate_registration(body):
    if not body.get("isAdult") or not all(body.get(key) for key in ("username", "password")):
        return error("invalid_registration", "Username, password, and 18+ acknowledgement are required.")
    if User.objects.filter(username=body["username"]).exists():
        return error("username_unavailable", "That username is unavailable.", 409)
    try:
        validate_password(body["password"], User(username=body["username"]))
    except ValidationError as exc:
        return error("weak_password", "; ".join(exc.messages))
    return None


def _register_closed_beta(body):
    digest = hashlib.sha256(str(body.get("inviteToken", "")).encode()).hexdigest()
    for attempt in range(3):
        try:
            with transaction.atomic():
                invite = BetaInvite.objects.select_for_update().filter(token_digest=digest, used_at__isnull=True, expires_at__gt=timezone.now()).first()
                if not invite:
                    return None, error("invite_required", "A valid closed-beta invite is required.", 403)
                user = User.objects.create_user(body["username"], password=body["password"])
                Profile.objects.create(user=user, username=user.username, age_attested_at=timezone.now())
                invite.used_at = timezone.now()
                invite.save(update_fields=["used_at"])
                return user, None
        except IntegrityError:
            return None, error("username_unavailable", "That username is unavailable.", 409)
        except OperationalError:
            if attempt == 2:
                return None, error("invite_required", "A valid closed-beta invite is required.", 403)
            time.sleep(0.02)


@require_http_methods(["POST"])
def register(request):
    if blocked := limited(request, "auth"):
        return blocked
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error("invalid_json", "Invalid request data.")
    if invalid := _validate_registration(body):
        return invalid
    if production():
        user, rejected = _register_closed_beta(body)
        if rejected:
            return rejected
    else:
        user = User.objects.create_user(body["username"], password=body["password"])
        Profile.objects.create(user=user, username=user.username, age_attested_at=timezone.now())
    login(request, user)
    rotate_token(request)
    return data({"username": user.username, "authenticated": True, "csrfToken": get_token(request)}, 201)


@require_http_methods(["POST"])
def login_view(request):
    if blocked := limited(request, "auth"):
        return blocked
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error("invalid_json", "Invalid request data.")
    user = authenticate(request, username=body.get("username"), password=body.get("password"))
    if not user:
        return error("invalid_credentials", "Invalid username or password.", 401)
    login(request, user)
    rotate_token(request)
    return data({"username": user.username, "authenticated": True, "csrfToken": get_token(request)})


@require_http_methods(["POST"])
def logout_view(request):
    logout(request)
    rotate_token(request)
    return data({"ok": True, "authenticated": False, "csrfToken": get_token(request)})
