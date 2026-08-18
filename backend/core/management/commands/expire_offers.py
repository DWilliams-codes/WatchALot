from django.core.management.base import BaseCommand
from core.models import Offer
from core.services.offers import expire
class Command(BaseCommand):
 def handle(self,*args,**kwargs):
  for item in Offer.objects.all(): expire(item)
