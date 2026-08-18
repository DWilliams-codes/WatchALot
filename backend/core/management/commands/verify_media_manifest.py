from django.core.management.base import BaseCommand, CommandError
from core.operations.media_manifest import verify
class Command(BaseCommand):
    def add_arguments(self, parser): parser.add_argument("name")
    def handle(self,*args,**options):
        try: verify(options["name"])
        except Exception as error: raise CommandError("media_manifest_verification_failed") from error
        self.stdout.write("media_manifest_verified")
