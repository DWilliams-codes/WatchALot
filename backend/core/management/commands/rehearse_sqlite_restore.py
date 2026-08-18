from django.core.management.base import BaseCommand, CommandError
from core.operations.sqlite_backup import rehearse
class Command(BaseCommand):
    def add_arguments(self, parser): parser.add_argument("name");parser.add_argument("target")
    def handle(self,*args,**options):
        try: rehearse(options["name"],options["target"])
        except Exception as error: raise CommandError("restore_rehearsal_failed") from error
        self.stdout.write("restore_rehearsal_passed")
