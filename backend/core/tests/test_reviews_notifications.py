import json
from django.contrib.auth.models import User
from django.test import TestCase
from core.models import Listing, MarketplaceTransaction, Profile, WatchItem
class ReviewTests(TestCase):
 def setUp(self):
  seller=User.objects.create_user("s",password="p");buyer=User.objects.create_user("b",password="p");self.s=Profile.objects.create(user=seller,username="s");self.b=Profile.objects.create(user=buyer,username="b");w=WatchItem.objects.create(profile=self.s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=self.s,asking_price="1.00");self.t=MarketplaceTransaction.objects.create(listing=l,buyer=self.b,seller=self.s,offer_snapshot={},listing_snapshot={},status="COMPLETED_DEMO")
 def test_completed_party_can_review_once(self):
  self.client.force_login(self.b.user);payload=json.dumps({"rating":5,"body":"synthetic"});self.assertEqual(self.client.post(f"/api/v1/transactions/{self.t.id}/reviews",payload,content_type="application/json",HTTP_IDEMPOTENCY_KEY="review-1").status_code,201);self.assertEqual(self.client.get("/api/v1/notifications").status_code,200)
