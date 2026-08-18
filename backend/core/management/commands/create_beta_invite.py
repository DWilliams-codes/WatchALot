import hashlib
import secrets
from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from core.models import BetaInvite

class Command(BaseCommand):
    help="Create one expiring, single-use closed-beta invite token."
    def add_arguments(self, parser): parser.add_argument("--hours",type=int,default=72)
    def handle(self,*args,**options):
        if options["hours"]<1 or options["hours"]>168: raise CommandError("--hours must be between 1 and 168.")
        token=secrets.token_urlsafe(32)
        BetaInvite.objects.create(token_digest=hashlib.sha256(token.encode()).hexdigest(),expires_at=timezone.now()+timedelta(hours=options["hours"]))
        self.stdout.write(token)
