from django.contrib.auth.models import User
from django.test import TestCase
from datetime import timedelta
from django.utils import timezone
from core.models import Listing, MarketplaceTransaction, Notification, Profile, WatchItem
from core.services.transactions import complete_due_inspection, transition
class TransactionStateTests(TestCase):
 def test_demo_transitions_are_server_side(self):
  su=User.objects.create_user("seller2");bu=User.objects.create_user("buyer2");s=Profile.objects.create(user=su,username="seller2");b=Profile.objects.create(user=bu,username="buyer2");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1")
  item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={})
  self.assertEqual(transition(item,"demo-payment-confirm",b).status,"FUNDS_CONFIRMED_DEMO")
  self.assertEqual(transition(item,"mark-shipped",s,"DEMO-TRACK-1").status,"SHIPPED_DEMO")
  self.assertEqual(transition(item,"demo-delivery-confirm",b).status,"INSPECTION_DEMO")
  self.assertEqual(transition(item,"dispute",b).status,"DISPUTED_DEMO")

 def test_available_actions_are_state_and_actor_specific(self):
  su=User.objects.create_user("seller4");bu=User.objects.create_user("buyer4");s=Profile.objects.create(user=su,username="seller4");b=Profile.objects.create(user=bu,username="buyer4");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1")
  item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={})
  self.client.force_login(bu)
  self.assertEqual(self.client.get(f"/api/v1/transactions/{item.id}").json()["availableActions"],["demo-payment-confirm","dispute"])
  transition(item,"demo-payment-confirm",b)
  self.client.force_login(su)
  self.assertEqual(self.client.get(f"/api/v1/transactions/{item.id}").json()["availableActions"],["mark-shipped","dispute"])

 def test_buyer_can_complete_during_inspection_and_command_completes_after_deadline(self):
  su=User.objects.create_user("seller5");bu=User.objects.create_user("buyer5");s=Profile.objects.create(user=su,username="seller5");b=Profile.objects.create(user=bu,username="buyer5");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1")
  item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={},status="INSPECTION_DEMO",inspection_deadline=timezone.now()+timedelta(hours=1))
  self.assertEqual(transition(item,"complete",b).status,"COMPLETED_DEMO")
  second=MarketplaceTransaction.objects.create(listing=Listing.objects.create(watch=WatchItem.objects.create(profile=s,brand="C",model="D"),seller=s,asking_price="1"),buyer=b,seller=s,offer_snapshot={},listing_snapshot={},status="INSPECTION_DEMO",inspection_deadline=timezone.now()-timedelta(seconds=1))
  self.assertEqual(complete_due_inspection(second).status,"COMPLETED_DEMO")
  self.assertEqual(Notification.objects.filter(kind="inspection_auto_completed",profile__in=[b,s]).count(),2)

 def test_staff_nonparty_can_cancel_through_http_action(self):
  su=User.objects.create_user("seller6");bu=User.objects.create_user("buyer6");staff=User.objects.create_user("staff6",is_staff=True);s=Profile.objects.create(user=su,username="seller6");b=Profile.objects.create(user=bu,username="buyer6");Profile.objects.create(user=staff,username="staff6");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1");item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={})
  self.client.force_login(staff)
  response=self.client.post(f"/api/v1/transactions/{item.id}/cancel-admin","{}",content_type="application/json",HTTP_IDEMPOTENCY_KEY="staff-cancel")
  self.assertEqual(response.status_code,200);self.assertEqual(response.json()["status"],"CANCELLED_ADMIN")

 def test_missing_tracking_has_its_own_stable_error_code(self):
  su=User.objects.create_user("seller7");bu=User.objects.create_user("buyer7");s=Profile.objects.create(user=su,username="seller7");b=Profile.objects.create(user=bu,username="buyer7");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1");item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={},status="FUNDS_CONFIRMED_DEMO")
  self.client.force_login(su)
  response=self.client.post(f"/api/v1/transactions/{item.id}/mark-shipped","{}",content_type="application/json",HTTP_IDEMPOTENCY_KEY="no-tracking")
  self.assertEqual(response.status_code,400);self.assertEqual(response.json()["error"]["code"],"tracking_required")

 def test_payment_action_replay_and_conflict_do_not_change_transition(self):
  su=User.objects.create_user("seller8");bu=User.objects.create_user("buyer8");s=Profile.objects.create(user=su,username="seller8");b=Profile.objects.create(user=bu,username="buyer8");w=WatchItem.objects.create(profile=s,brand="A",model="B");l=Listing.objects.create(watch=w,seller=s,asking_price="1");item=MarketplaceTransaction.objects.create(listing=l,buyer=b,seller=s,offer_snapshot={},listing_snapshot={})
  self.client.force_login(bu);headers={"HTTP_IDEMPOTENCY_KEY":"payment-replay"}
  first=self.client.post(f"/api/v1/transactions/{item.id}/demo-payment-confirm","{}",content_type="application/json",**headers)
  replay=self.client.post(f"/api/v1/transactions/{item.id}/demo-payment-confirm","{}",content_type="application/json",**headers)
  conflict=self.client.post(f"/api/v1/transactions/{item.id}/demo-payment-confirm",'{"extra":true}',content_type="application/json",**headers)
  item.refresh_from_db();self.assertEqual(first.json(),replay.json());self.assertEqual(conflict.status_code,409);self.assertEqual(item.status,"FUNDS_CONFIRMED_DEMO")
