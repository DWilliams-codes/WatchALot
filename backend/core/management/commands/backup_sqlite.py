from django.core.management.base import BaseCommand, CommandError
from core.operations.sqlite_backup import backup
class Command(BaseCommand):
    def add_arguments(self, parser): parser.add_argument("name")
    def handle(self,*args,**options):
        try: backup(options["name"])
        except Exception as error: raise CommandError("backup_failed") from error
        self.stdout.write("backup_created")
