import hashlib
import hmac
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from hashlib import sha256
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core.cache import cache
from django.contrib.auth.models import User
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, close_old_connections
from django.test import Client, RequestFactory, TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from config import env
from core.models import BetaInvite, ThrottleBucket
from core.providers.registry import get_registry
from core.throttle import _production_limited


PRODUCTION_MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "core.feature_flags.ProductionCapabilityMiddleware", *[item for item in settings.MIDDLEWARE if item != "django.middleware.security.SecurityMiddleware"]]
PRODUCTION = dict(WATCHALOT_MODE="production", MIDDLEWARE=PRODUCTION_MIDDLEWARE, DEBUG=False, ALLOWED_HOSTS=["beta.example.invalid", "testserver"], SECRET_KEY="Closed-Beta-Test-Secret-A1!safe-and-synthetic-20260817-Alpha", WATCHALOT_THROTTLE_HMAC_KEY="Closed-beta-throttle-key-ABC123!safe-and-synthetic-67890", ADMIN_ENABLED=False, WATCHALOT_SINGLE_INSTANCE_LOCK_PATH="C:/closed-beta/instance.lock", WATCHALOT_TRUST_PROXY_SSL=False, WATCHALOT_TRUSTED_PROXY_NETWORKS=(), SECURE_SSL_REDIRECT=False, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True, SECURE_HSTS_SECONDS=31_536_000, SECURE_HSTS_INCLUDE_SUBDOMAINS=True)


@override_settings(**PRODUCTION)
class ClosedBetaTests(TestCase):
    def setUp(self):
        super().setUp()
        self.client.defaults["wsgi.url_scheme"] = "https"
        self.client.defaults["SERVER_PORT"] = "443"

    def invite(self, token="synthetic-beta-token", **kwargs):
        return BetaInvite.objects.create(token_digest=hashlib.sha256(token.encode()).hexdigest(), expires_at=kwargs.get("expires_at", timezone.now() + timedelta(hours=1)))

    def payload(self, username="beta_member", token="synthetic-beta-token", password="a-safe-closed-beta-password"):
        return {"username": username, "password": password, "isAdult": True, "inviteToken": token}

    def post(self, payload):
        return self.client.post("/api/v1/auth/register", json.dumps(payload), content_type="application/json")

    def test_meta_direct_routes_upload_and_health_fail_closed(self):
        meta = self.client.get("/api/v1/meta").json()
        self.assertEqual(meta["mode"], "closed_beta")
        self.assertTrue(meta["capabilities"]["community"])
        self.assertTrue(meta["capabilities"]["collections"])
        self.assertFalse(meta["capabilities"]["marketplace"])
        for path in ("/api/v1/search?q=x", "/api/v1/listings", "/api/v1/listings/1/offers", "/api/v1/offers/1/accept", "/api/v1/transactions", "/api/v1/transactions/1/reviews"):
            self.assertEqual(self.client.get(path).status_code, 403)
        self.assertEqual(self.client.post("/api/v1/watches/1/photos", {}).status_code, 403)
        self.assertEqual(self.client.get("/api/v1/health/live").json()["status"], "live")

    def test_invite_invalid_expired_replay_and_digest_only(self):
        self.assertEqual(self.post(self.payload()).status_code, 403)
        expired = self.invite("expired", expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.post(self.payload(username="expired_user", token="expired")).status_code, 403)
        expired.refresh_from_db(); self.assertIsNone(expired.used_at)
        invite = self.invite()
        self.assertEqual(self.post(self.payload()).status_code, 201)
        self.assertEqual(self.post(self.payload(username="replay_user")).status_code, 403)
        invite.refresh_from_db()
        self.assertIsNotNone(invite.used_at)
        self.assertNotIn("synthetic-beta-token", invite.token_digest)

    def test_validation_rolls_back_invite_consumption(self):
        User.objects.create_user("taken", password="a-safe-closed-beta-password")
        username_invite = self.invite("taken-token")
        self.assertEqual(self.post(self.payload(username="taken", token="taken-token")).status_code, 409)
        username_invite.refresh_from_db(); self.assertIsNone(username_invite.used_at)
        weak_invite = self.invite("weak-token")
        self.assertEqual(self.post(self.payload(username="weak_user", token="weak-token", password="short")).status_code, 400)
        weak_invite.refresh_from_db(); self.assertIsNone(weak_invite.used_at)

    def test_csrf_enforced_for_invite_registration(self):
        self.invite()
        secure_client = Client(enforce_csrf_checks=True)
        secure_client.defaults["wsgi.url_scheme"] = "https"
        secure_client.defaults["SERVER_PORT"] = "443"
        self.assertEqual(secure_client.post("/api/v1/auth/register", json.dumps(self.payload()), content_type="application/json").status_code, 403)

    def test_production_throttle_is_hmac_hashed_and_cleanup_removes_expired(self):
        factory = RequestFactory()
        request = factory.post("/api/v1/auth/login", REMOTE_ADDR="203.0.113.8")
        for _ in range(10):
            self.assertIsNone(_production_limited(request, "auth"))
        self.assertEqual(_production_limited(request, "auth").status_code, 429)
        bucket = ThrottleBucket.objects.get()
        expected = hmac.new(settings.WATCHALOT_THROTTLE_HMAC_KEY.encode(), b"auth:203.0.113.8", sha256).hexdigest()
        self.assertEqual(bucket.key_digest, expected)
        self.assertNotIn("203.0.113.8", bucket.key_digest)
        ThrottleBucket.objects.create(scope="reports", key_digest="a" * 64, window_started=timezone.now() - timedelta(minutes=3))
        call_command("purge_throttle_buckets")
        self.assertEqual(ThrottleBucket.objects.filter(scope="reports").count(), 0)

    def test_provider_registry_rejects_production(self):
        with self.assertRaises(ImproperlyConfigured):
            get_registry("demo")

    def test_readiness_and_preflight_reject_missing_persistent_media(self):
        with TemporaryDirectory() as root:
            missing_media = os.path.join(root, "missing-media")
            with override_settings(MEDIA_ROOT=missing_media, DATABASES=settings.DATABASES, WATCHALOT_SINGLE_INSTANCE_LOCK_PATH=os.path.join(root, "instance.lock")):
                self.assertEqual(self.client.get("/api/v1/health/ready").status_code, 503)
                with self.assertRaises(CommandError):
                    call_command("production_preflight", verbosity=0)

    def test_preflight_rejects_missing_original_database_before_connection_or_creation(self):
        with TemporaryDirectory() as root:
            missing = os.path.join(root, "absent", "production.sqlite3")
            with override_settings(DATABASES={"default": {"NAME": missing}}, WATCHALOT_ORIGINAL_DATABASE_PATH=missing):
                with patch("core.management.commands.production_preflight.connection.ensure_connection") as ensure_connection:
                    with self.assertRaises(CommandError):
                        call_command("production_preflight", verbosity=0)
            self.assertFalse(os.path.exists(os.path.dirname(missing)))
            ensure_connection.assert_not_called()


class ClosedBetaConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        super().setUp()
        cache.clear()
        ThrottleBucket.objects.all().delete()

    def tearDown(self):
        ThrottleBucket.objects.all().delete()
        cache.clear()
        super().tearDown()

    @override_settings(**PRODUCTION)
    def test_concurrent_invite_registration_has_one_success(self):
        def register(username, identity, token):
            close_old_connections()
            client = Client()
            client.defaults["wsgi.url_scheme"] = "https"
            client.defaults["SERVER_PORT"] = "443"
            client.defaults["REMOTE_ADDR"] = identity
            response = client.post("/api/v1/auth/register", json.dumps({"username": username, "password": "a-safe-closed-beta-password", "isAdult": True, "inviteToken": token}), content_type="application/json")
            close_old_connections()
            return response.status_code
        for index in range(3):
            token = f"concurrent-synthetic-token-{index}"
            invite = BetaInvite.objects.create(token_digest=hashlib.sha256(token.encode()).hexdigest(), expires_at=timezone.now() + timedelta(hours=1))
            with ThreadPoolExecutor(max_workers=2) as pool:
                statuses = list(pool.map(lambda value: register(*value), ((f"concurrent_{index}_one", f"198.51.100.{index * 2 + 1}", token), (f"concurrent_{index}_two", f"198.51.100.{index * 2 + 2}", token))))
            invite.refresh_from_db()
            self.assertNotIn(429, statuses, statuses)
            self.assertEqual(statuses.count(201), 1, statuses)
            self.assertIsNotNone(invite.used_at)
        self.assertEqual(User.objects.filter(username__startswith="concurrent_").count(), 3)

    @override_settings(**PRODUCTION)
    def test_throttle_race_fails_closed_without_plain_identifier(self):
        factory = RequestFactory()
        request = factory.post("/api/v1/auth/login", REMOTE_ADDR="198.51.100.4")
        with patch("core.throttle.ThrottleBucket.objects.create", side_effect=IntegrityError):
            response = _production_limited(request, "auth")
        self.assertEqual(response.status_code, 429)


class ProductionEnvironmentTests(TestCase):
    def test_unsafe_secret_hosts_and_origins_are_rejected(self):
        with patch.dict(os.environ, {"WATCHALOT_SECRET_KEY": "a" * 64}, clear=False):
            with self.assertRaises(ImproperlyConfigured): env.strong_secret("WATCHALOT_SECRET_KEY")
        for value in ("*.example.invalid", ".example.invalid"):
            with patch.dict(os.environ, {"WATCHALOT_ALLOWED_HOSTS": value}, clear=False):
                with self.assertRaises(ImproperlyConfigured): env.csv("WATCHALOT_ALLOWED_HOSTS")
        with patch.dict(os.environ, {"WATCHALOT_CSRF_TRUSTED_ORIGINS": "http://beta.example.invalid"}, clear=False):
            with self.assertRaises(ImproperlyConfigured): env.csv("WATCHALOT_CSRF_TRUSTED_ORIGINS", https=True)
