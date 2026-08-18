import os
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from core.feature_flags import capabilities
from core.readiness import persistent_paths_ready
from core.operations.paths import configured_path, root, roots
from core.operations.sqlite_backup import _key as operations_key, validate_database
from core.single_instance import enforce


class Command(BaseCommand):
    help = "Fail closed unless the closed-beta production configuration is usable."

    def handle(self, *args, **options):
        if getattr(settings, "WATCHALOT_MODE", "demo") != "production":
            raise CommandError("Production preflight requires config.settings_production.")
        original = getattr(settings, "WATCHALOT_ORIGINAL_DATABASE_PATH", settings.DATABASES["default"]["NAME"])
        try:
            database = configured_path(original)
            configured = configured_path(settings.DATABASES["default"]["NAME"])
        except Exception as error:
            raise CommandError("Production database is unavailable.") from error
        if database != configured or not os.path.lexists(database) or not database.is_file():
            raise CommandError("Production database is unavailable.")
        # This is intentionally first: no Django connection or path creation may
        # occur until the original configured SQLite path is a safe regular file.
        try:
            validate_database(database)
        except Exception as error:
            raise CommandError("Production database is unavailable.") from error
        if not persistent_paths_ready():
            raise CommandError("Production persistent paths are not ready.")
        roots(); root("MEDIA_ROOT"); operations_key()
        enforce()
        call_command("check", deploy=True, verbosity=0)
        connection.ensure_connection()
        executor = MigrationExecutor(connection)
        if executor.migration_plan(executor.loader.graph.leaf_nodes()):
            raise CommandError("Production database has unapplied migrations.")
        expected_disabled = ("marketplace", "searchResults", "photoUpload", "payments", "kyc", "watchAuthentication", "valuation", "externalMarket", "outboundNotifications")
        if any(capabilities()[name] for name in expected_disabled):
            raise CommandError("Production disabled capability configuration is unsafe.")
        if not getattr(settings, "WATCHALOT_SINGLE_INSTANCE_LOCK_PATH", None):
            raise CommandError("Production single-instance enforcement is unavailable.")
        self.stdout.write(self.style.SUCCESS("Closed-beta production preflight passed."))
