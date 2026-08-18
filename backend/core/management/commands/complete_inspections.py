from django.core.management.base import BaseCommand
from core.models import MarketplaceTransaction
from core.services.transactions import complete_due_inspection
class Command(BaseCommand):
 def handle(self,*args,**kwargs):
  for item in MarketplaceTransaction.objects.filter(status="INSPECTION_DEMO"):
   try: complete_due_inspection(item)
   except ValueError: pass
