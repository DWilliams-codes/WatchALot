import io
import json
import os
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from django.db.migrations.loader import MigrationLoader
from django.conf import settings
from django.http import HttpResponse, HttpResponseRedirect
from django.test import RequestFactory, SimpleTestCase, override_settings

from config import env
from core.observability import ObservabilityMiddleware, new_request_id
from core.operations import media_manifest, paths, sqlite_backup
from core.operations.status import status
from core import single_instance
from core.single_instance import OPERATIONS_COMMANDS, enforce, operations_command, release


KEY = "Operations-Hmac-Key-A1!safe-and-synthetic-20260817-closed-beta"


class ObservabilityTests(SimpleTestCase):
    def test_generated_id_ignores_canaries_and_logs_only_allowlist(self):
        request = RequestFactory().generic("METHOD_SECRET", "/api/v1/meta?invite=query-secret", data="body-secret", HTTP_X_REQUEST_ID="client-controlled", HTTP_COOKIE="cookie-secret")
        request.resolver_match = SimpleNamespace(route="route?invite=resolver-secret")
        stream = io.StringIO()
        with redirect_stdout(stream):
            response = ObservabilityMiddleware(lambda value: HttpResponse(status=403))(request)
        self.assertRegex(response["X-Request-ID"], r"^[0-9a-f]{32}$")
        event = json.loads(stream.getvalue())
        self.assertEqual(set(event), {"timestamp", "level", "event", "id", "method", "resolver", "status", "duration"})
        self.assertEqual(event["method"], "OTHER")
        self.assertEqual(event["resolver"], "unresolved")
        for canary in ("query-secret", "body-secret", "cookie-secret", "resolver-secret", "client-controlled"):
            self.assertNotIn(canary, stream.getvalue())

    def test_redirect_denial_exception_and_concurrent_ids_are_safe(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            redirect = ObservabilityMiddleware(lambda value: HttpResponseRedirect("/safe"))(RequestFactory().get("/"))
            denial = ObservabilityMiddleware(lambda value: HttpResponse(status=403))(RequestFactory().get("/"))
            with self.assertRaisesRegex(RuntimeError, "raised-secret"):
                ObservabilityMiddleware(lambda value: (_ for _ in ()).throw(RuntimeError("raised-secret")))(RequestFactory().get("/?token=raised-secret"))
        self.assertEqual(redirect.status_code, 302)
        self.assertEqual(denial.status_code, 403)
        self.assertNotIn("raised-secret", stream.getvalue())
        with ThreadPoolExecutor(max_workers=8) as executor:
            identifiers = list(executor.map(lambda _: new_request_id(), range(64)))
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_fallback_and_raw_logger_policy_never_serialize_exception(self):
        with patch("core.observability.json.dumps", side_effect=ValueError("serialization-secret")):
            stream = io.StringIO()
            with redirect_stdout(stream):
                response = ObservabilityMiddleware(lambda value: HttpResponse(status=500))(RequestFactory().get("/"))
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("serialization-secret", stream.getvalue())


class OperationsTests(SimpleTestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        base = Path(self.temp.name)
        self.backups, self.rehearsals, self.media = base / "backups", base / "rehearsals", base / "media"
        for path in (self.backups, self.rehearsals, self.media):
            path.mkdir(mode=0o700)
            if os.name != "nt": os.chmod(path, 0o700)
        self.lock = base / "instance.lock"
        self.database = base / "source.sqlite3"
        self._make_database()
        self.override = override_settings(DATABASES={"default": {"NAME": self.database}}, WATCHALOT_BACKUP_ROOT=self.backups, WATCHALOT_REHEARSAL_ROOT=self.rehearsals, MEDIA_ROOT=self.media, WATCHALOT_SINGLE_INSTANCE_LOCK_PATH=self.lock, WATCHALOT_OPERATIONS_HMAC_KEY=KEY, WATCHALOT_OPERATIONS_MEDIA_MANIFEST="media")
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.temp.cleanup()

    def _make_database(self):
        connection = sqlite3.connect(self.database)
        connection.execute("CREATE TABLE django_migrations (app varchar(255), name varchar(255))")
        connection.execute("CREATE TABLE parent (id integer primary key)")
        for app, name in MigrationLoader(None, ignore_no_migrations=True).graph.leaf_nodes():
            connection.execute("INSERT INTO django_migrations (app, name) VALUES (?, ?)", (app, name))
        connection.commit()
        connection.close()

    def test_backup_restore_validates_migrations_tampering_and_existing_target(self):
        self.assertEqual(sqlite_backup.backup("safe"), "safe.sqlite3")
        self.assertEqual(sqlite_backup.rehearse("safe", "isolated"), "isolated.sqlite3")
        with self.assertRaises(Exception): sqlite_backup.rehearse("safe", "isolated")
        manifest = self.backups / "safe.sqlite3.manifest.json"
        with override_settings(WATCHALOT_OPERATIONS_HMAC_KEY="wrong-but-still-long-enough-key-material-for-test-only-value"):
            with self.assertRaises(Exception): sqlite_backup.rehearse("safe", "other")
        manifest.write_text("{}", encoding="utf-8")
        with self.assertRaises(Exception): sqlite_backup.rehearse("safe", "other")
        with self.assertRaises(Exception): sqlite_backup.backup("../traversal")

    def test_backup_rejects_stale_fk_invalid_corrupt_and_cleans_partial(self):
        connection = sqlite3.connect(self.database)
        connection.execute("DELETE FROM django_migrations")
        connection.commit(); connection.close()
        with self.assertRaises(Exception): sqlite_backup.backup("stale")
        self.assertFalse((self.backups / "stale.sqlite3.partial").exists())
        self.database.unlink(); self._make_database()
        connection = sqlite3.connect(self.database)
        connection.execute("CREATE TABLE child (parent_id integer REFERENCES parent(id))")
        connection.execute("INSERT INTO child VALUES (99)")
        connection.commit(); connection.close()
        with self.assertRaises(Exception): sqlite_backup.backup("foreign")
        self.assertFalse((self.backups / "foreign.sqlite3.partial").exists())
        self.database.write_bytes(b"not-a-sqlite-database")
        with self.assertRaises(Exception): sqlite_backup.backup("corrupt")
        self.assertFalse((self.backups / "corrupt.sqlite3.partial").exists())

    def test_media_manifest_detects_changed_extra_missing_and_path_escape(self):
        item = self.media / "synthetic.bin"; item.write_bytes(b"safe")
        self.assertEqual(media_manifest.build("media"), "media.media.manifest.json")
        self.assertTrue(media_manifest.verify("media"))
        (self.media / "extra.bin").write_bytes(b"extra")
        with self.assertRaises(Exception): media_manifest.verify("media")
        (self.media / "extra.bin").unlink(); item.unlink()
        with self.assertRaises(Exception): media_manifest.verify("media")
        item.write_bytes(b"changed")
        with self.assertRaises(Exception): media_manifest.verify("media")
        with self.assertRaises(Exception): media_manifest.build("../escape")

    def test_media_manifest_rejects_symlink_entries(self):
        target = self.media / "target.bin"; target.write_bytes(b"safe")
        link = self.media / "linked.bin"
        try:
            os.symlink(target, link)
        except OSError:
            self.skipTest("The local platform does not permit synthetic symlinks.")
        with self.assertRaises(Exception): media_manifest.build("linked")

    def test_media_symlink_collision_status_and_lock_allowlist_fail_closed(self):
        item = self.media / "synthetic.bin"; item.write_bytes(b"safe")
        self.assertEqual(media_manifest.build("media"), "media.media.manifest.json")
        self.assertEqual(status()["media"], "ready")
        self.lock.write_text("lock", encoding="utf-8")
        self.assertEqual(status()["media"], "ready")
        with override_settings(WATCHALOT_BACKUP_ROOT=self.media):
            self.assertEqual(status()["backup"], "unavailable")
        entrypoint = str(Path(settings.BASE_DIR) / "backend" / "manage.py")
        with patch.object(sys, "argv", [entrypoint, "backup_sqlite"]): self.assertTrue(operations_command())
        with patch.object(sys, "argv", [entrypoint, "production_preflight"]): self.assertFalse(operations_command())
        self.assertEqual(OPERATIONS_COMMANDS, {"backup_sqlite", "rehearse_sqlite_restore", "build_media_manifest", "verify_media_manifest", "operations_status"})

    def test_concurrent_same_name_operations_leave_one_complete_winner(self):
        def race(operation):
            with ThreadPoolExecutor(max_workers=2) as executor:
                results = list(executor.map(lambda _: self._operation_outcome(operation), range(2)))
            self.assertEqual(results.count("ok"), 1)
            self.assertEqual(results.count("failed"), 1)

        race(lambda: sqlite_backup.backup("race"))
        self.assertTrue((self.backups / "race.sqlite3").is_file())
        self.assertTrue((self.backups / "race.sqlite3.manifest.json").is_file())
        race(lambda: sqlite_backup.rehearse("race", "restore-race"))
        self.assertTrue((self.rehearsals / "restore-race.sqlite3").is_file())
        (self.media / "item.bin").write_bytes(b"synthetic")
        race(lambda: media_manifest.build("manifest-race"))
        self.assertTrue((self.backups / "manifest-race.media.manifest.json").is_file())
        self.assertTrue(media_manifest.verify("manifest-race"))

    @staticmethod
    def _operation_outcome(operation):
        try:
            operation()
            return "ok"
        except Exception:
            return "failed"

    def test_configured_paths_reject_synthetic_link_before_resolve(self):
        with patch.dict(os.environ, {"WATCHALOT_TEST_PATH": str(self.temp.name)}):
            with patch("config.env.os.path.lexists", return_value=True), patch("config.env.os.path.islink", return_value=True):
                for setting in ("WATCHALOT_DATABASE_PATH", "WATCHALOT_MEDIA_ROOT", "WATCHALOT_BACKUP_ROOT", "WATCHALOT_REHEARSAL_ROOT", "WATCHALOT_INSTANCE_LOCK_PATH"):
                    with self.assertRaises(Exception): env.persistent_path("WATCHALOT_TEST_PATH", Path("C:\\repository"))
            with patch("config.env.os.path.lexists", return_value=True), patch("config.env.os.path.islink", return_value=False), patch("config.env.os.path.isjunction", return_value=True, create=True):
                with self.assertRaises(Exception): env.persistent_path("WATCHALOT_TEST_PATH", Path("C:\\repository"))
        with patch("core.operations.paths.os.path.islink", return_value=False), patch("core.operations.paths.os.path.isjunction", return_value=True, create=True):
            with self.assertRaises(Exception): paths.configured_path(self.database)

    def test_enforce_bypasses_only_exact_operational_commands_in_production(self):
        with override_settings(WATCHALOT_MODE="production", WATCHALOT_SINGLE_INSTANCE_LOCK_PATH=self.lock):
            release()
            try:
                entrypoint = str(Path(settings.BASE_DIR) / "backend" / "manage.py")
                self.assertTrue(Path(entrypoint).is_file())
                for command in OPERATIONS_COMMANDS:
                    self.lock.write_text("other", encoding="utf-8")
                    with patch.object(sys, "argv", [entrypoint, command]):
                        self.assertTrue(operations_command())
                        enforce()
                        self.assertEqual(self.lock.read_text(encoding="utf-8"), "other")
                    self.lock.unlink()
                for command in ("ordinary_command", "unknown_operation"):
                    self.lock.write_text("other", encoding="utf-8")
                    with patch.object(sys, "argv", [entrypoint, command]):
                        with self.assertRaises(Exception): enforce()
                    self.lock.unlink()
                for lookalike in ("wsgi.py", str(Path(settings.BASE_DIR) / "backend" / "wsgi.py")):
                    self.lock.write_text("other", encoding="utf-8")
                    with patch.object(sys, "argv", [lookalike, "backup_sqlite"]):
                        with self.assertRaises(Exception): enforce()
                    self.lock.unlink()
            finally:
                release()
                self.lock.unlink(missing_ok=True)
