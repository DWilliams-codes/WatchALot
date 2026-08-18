from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import ThrottleBucket

class Command(BaseCommand):
    help="Remove expired hashed closed-beta throttle buckets."
    def handle(self,*args,**options):
        count,_=ThrottleBucket.objects.filter(window_started__lt=timezone.now()-timedelta(minutes=2)).delete()
        self.stdout.write(str(count))
