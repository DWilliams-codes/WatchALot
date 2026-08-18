from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from datetime import timedelta
import secrets
from django.utils import timezone
from core.models import Listing, MarketplaceTransaction, Offer, Post, Profile, Review, WatchItem
from core.services.offers import accept
from core.services.transactions import transition

class Command(BaseCommand):
    help = "Create idempotent synthetic Watchalot local-demo data."
    def handle(self, *args, **kwargs):
        profiles=[]
        for username in ("demo_buyer","demo_seller","demo_moderator"):
            user,created=User.objects.get_or_create(username=username)
            if created:
                password=secrets.token_urlsafe(18)
                user.set_password(password)
                if username == "demo_moderator": user.is_staff=True
                user.save()
                self.stdout.write(f"Created {username}; one-time local password: {password}")
            elif username == "demo_moderator" and not user.is_staff:
                user.is_staff=True; user.save(update_fields=["is_staff"])
            profiles.append(Profile.objects.get_or_create(user=user,username=username)[0])
        seller=profiles[1]; Post.objects.get_or_create(profile=seller,body="Synthetic local demo watch post.")
        watch,_=WatchItem.objects.get_or_create(profile=seller,brand="Example",model="Demo Chronograph",reference="DEMO-001")
        listing,_=Listing.objects.get_or_create(watch=watch,seller=seller,asking_price="1000.00")
        offer,_=Offer.objects.get_or_create(listing=listing,buyer=profiles[0],amount="950.00",defaults={"expires_at":timezone.now()+timedelta(hours=24),"message":"Synthetic offer","proposer":profiles[0],"recipient":seller,"direction":"BUYER_TO_SELLER"})
        transaction=MarketplaceTransaction.objects.filter(listing=listing).first()
        if transaction is None:
            transaction=accept(offer,seller)
            transaction=transition(transaction,"demo-payment-confirm",profiles[0])
            transaction=transition(transaction,"mark-shipped",seller,"DEMO-SEED-1")
            transaction=transition(transaction,"demo-delivery-confirm",profiles[0])
            transaction.inspection_deadline=timezone.now()-timedelta(seconds=1);transaction.save(update_fields=["inspection_deadline"])
            transition(transaction,"complete",profiles[0])
        Review.objects.get_or_create(transaction=transaction,author=profiles[0],defaults={"reviewee":seller,"rating":5,"body":"Synthetic completed local-demo journey."})
        self.stdout.write(self.style.SUCCESS("Synthetic local demo seed ready; no funds or providers involved."))
