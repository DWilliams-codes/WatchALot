import json
from django.core.management.base import BaseCommand, CommandError
from core.operations.status import status
class Command(BaseCommand):
    def handle(self,*args,**options):
        value=status(); self.stdout.write(json.dumps(value,separators=(",",":"),sort_keys=True))
        if "unavailable" in value.values(): raise CommandError("operations_unavailable")
