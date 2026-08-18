import json
from django.contrib.auth.models import User
from django.test import TestCase
from core.models import Listing, Notification, Profile, WatchItem

class MarketplaceTests(TestCase):
 def setUp(self):
  self.user=User.objects.create_user("seller",password="pw");self.profile=Profile.objects.create(user=self.user,username="seller")
  self.buyer=User.objects.create_user("buyer",password="pw");self.buyer_profile=Profile.objects.create(user=self.buyer,username="buyer")
 def post(self,url,payload): return self.client.post(url,data=json.dumps(payload),content_type="application/json",HTTP_IDEMPOTENCY_KEY=f"key-{url}-{json.dumps(payload,sort_keys=True)}"[:120])
 def test_profile_post_watch_listing_offer_flow(self):
  self.client.force_login(self.user)
  self.assertEqual(self.client.patch("/api/v1/profile",data='{"bio":"hello"}',content_type="application/json").status_code,200)
  self.assertEqual(self.post("/api/v1/posts",{"body":"watch"}).status_code,201)
  response=self.post("/api/v1/watches",{"brand":"Demo","model":"One"});self.assertEqual(response.status_code,201);watch=response.json()["id"]
  listing=self.post("/api/v1/listings",{"watchId":watch,"askingPrice":"10.00"});self.assertEqual(listing.status_code,201)
  self.client.force_login(self.buyer)
  offer=self.post(f"/api/v1/listings/{listing.json()['id']}/offers",{"amount":"9.00"});self.assertEqual(offer.status_code,201)
  self.client.force_login(self.user)
  accepted=self.post(f"/api/v1/offers/{offer.json()['id']}/accept",{});self.assertEqual(accepted.status_code,200);self.assertEqual(accepted.json()["status"],"PAYMENT_PENDING_DEMO")
 def test_visibility_and_follow(self):
  self.profile.profile_visibility="PRIVATE";self.profile.collection_visibility="PRIVATE";self.profile.save();self.assertEqual(self.client.get("/api/v1/profiles/seller").status_code,404)
  self.client.force_login(self.buyer);self.assertEqual(self.post("/api/v1/profiles/seller/follow",{}).status_code,201)
  self.client.force_login(self.user);self.assertEqual(self.post("/api/v1/profiles/seller/follow",{}).status_code,400)
 def test_comments_notifications_and_report(self):
  self.client.force_login(self.user)
  post=self.post("/api/v1/posts",{"body":"discussion"}).json()["id"]
  comment=self.post(f"/api/v1/posts/{post}/comments",{"body":"reply"});self.assertEqual(comment.status_code,201)
  self.assertEqual(self.client.get(f"/api/v1/posts/{post}/comments").status_code,200)
  self.assertEqual(self.client.post(f"/api/v1/posts/{post}/like").status_code,201)
  self.assertTrue(self.client.get("/api/v1/feed").json()[0]["liked"])
  self.assertEqual(self.client.delete(f"/api/v1/posts/{post}/like").json(),{"liked":False})
  self.assertFalse(self.client.get("/api/v1/feed").json()[0]["liked"])
  self.assertEqual(self.post("/api/v1/reports",{"reason":"synthetic moderation report"}).status_code,201)
 def test_search_collection_and_listing_patch(self):
  self.client.force_login(self.user)
  watch=self.post("/api/v1/watches",{"brand":"Rolex","model":"Demo"}).json()["id"]
  listing=self.post("/api/v1/listings",{"watchId":watch,"askingPrice":"10"}).json()["id"]
  self.assertEqual(self.client.get("/api/v1/search?q=Rolex").status_code,200)
  self.assertEqual(self.client.get("/api/v1/collections/seller").status_code,200)
  self.assertEqual(self.client.patch(f"/api/v1/listings/{listing}",data='{"askingPrice":"12"}',content_type="application/json").status_code,200)
  self.assertEqual(self.client.get("/api/v1/listings?brand=Rolex&minPrice=10&maxPrice=20").status_code,200)
  self.assertEqual(self.client.get("/api/v1/listings?minPrice=not-a-price").status_code,400)

 def test_offer_creation_notifies_recipient(self):
  self.client.force_login(self.user)
  watch=self.post("/api/v1/watches",{"brand":"Rolex","model":"Demo"}).json()["id"]
  listing=self.post("/api/v1/listings",{"watchId":watch,"askingPrice":"10"}).json()["id"]
  self.client.force_login(self.buyer)
  self.assertEqual(self.post(f"/api/v1/listings/{listing}/offers",{"amount":"9"}).status_code,201)
  self.assertTrue(Notification.objects.filter(profile=self.profile,kind="new_offer").exists())
 def test_idempotency_replays_and_rejects_mismatch(self):
  self.client.force_login(self.user);headers={"HTTP_IDEMPOTENCY_KEY":"repeat-watch"}
  first=self.client.post("/api/v1/watches",data='{"brand":"A","model":"B"}',content_type="application/json",**headers)
  again=self.client.post("/api/v1/watches",data='{"brand":"A","model":"B"}',content_type="application/json",**headers)
  conflict=self.client.post("/api/v1/watches",data='{"brand":"A","model":"C"}',content_type="application/json",**headers)
  self.assertEqual(first.json(),again.json());self.assertEqual(conflict.status_code,409)

 def test_distinct_idempotency_keys_cannot_create_duplicate_listing(self):
  self.client.force_login(self.user)
  watch=self.post("/api/v1/watches",{"brand":"One","model":"Listing"}).json()["id"]
  payload=json.dumps({"watchId":watch,"askingPrice":"100"})
  first=self.client.post("/api/v1/listings",payload,content_type="application/json",HTTP_IDEMPOTENCY_KEY="listing-one")
  second=self.client.post("/api/v1/listings",payload,content_type="application/json",HTTP_IDEMPOTENCY_KEY="listing-two")
  self.assertEqual(first.status_code,201)
  self.assertEqual(second.status_code,409);self.assertEqual(second.json()["error"]["code"],"listing_exists")
  self.assertEqual(Listing.objects.filter(watch_id=watch).count(),1)

 def test_watch_create_validates_and_persists_every_exposed_metadata_field(self):
  self.client.force_login(self.user)
  payload={"brand":"Demo","model":"Field Test","reference":"REF-1","box":True,"papers":False,"isVisible":True,"isPublic":False,"condition":"EXCELLENT","description":"Synthetic collection note","saleStatus":"FOR_SALE","ownerValue":"1250.50","ownershipDisclosure":"Synthetic owner disclosure"}
  response=self.post("/api/v1/watches",payload)
  self.assertEqual(response.status_code,201)
  self.assertEqual(response.json()["description"],"Synthetic collection note")
  self.assertEqual(response.json()["saleStatus"],"FOR_SALE")
  item=WatchItem.objects.get(pk=response.json()["id"])
  self.assertEqual((item.condition,item.notes,item.is_public,item.sale_status,str(item.owner_value),item.ownership_disclosure),("EXCELLENT","Synthetic collection note",False,"FOR_SALE","1250.50","Synthetic owner disclosure"))
  invalid=self.post("/api/v1/watches",{"brand":"Bad","model":"Watch","condition":"UNKNOWN","ownerValue":"-1"})
  self.assertEqual(invalid.status_code,400);self.assertEqual(invalid.json()["error"]["code"],"invalid_watch")
