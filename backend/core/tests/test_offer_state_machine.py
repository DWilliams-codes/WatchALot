from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from core.models import AuditEvent, Listing, MarketplaceTransaction, Notification, Offer, Profile, WatchItem
from core.services.offers import accept, counter, decline

class OfferStateTests(TestCase):
    def setUp(self):
        seller_user=User.objects.create_user("seller3",password="safe-pass-123")
        buyer_user=User.objects.create_user("buyer3",password="safe-pass-123")
        rival_user=User.objects.create_user("rival3",password="safe-pass-123")
        self.seller=Profile.objects.create(user=seller_user,username="seller3")
        self.buyer=Profile.objects.create(user=buyer_user,username="buyer3")
        self.rival=Profile.objects.create(user=rival_user,username="rival3")
        watch=WatchItem.objects.create(profile=self.seller,brand="Demo",model="Offer")
        self.listing=Listing.objects.create(watch=watch,seller=self.seller,asking_price="20.00")

    def test_counter_creates_a_new_expiring_offer(self):
        offer=Offer.objects.create(listing=self.listing,buyer=self.buyer,amount="10.00",expires_at=timezone.now()+timedelta(hours=24))
        created=counter(offer,self.seller,"12.00","synthetic")
        offer.refresh_from_db()
        self.assertEqual(offer.status,Offer.COUNTERED)
        self.assertEqual(created.buyer,self.buyer)
        self.assertEqual(created.counter_to,offer)

    def test_accept_creates_one_transaction_and_closes_rivals(self):
        offer=Offer.objects.create(listing=self.listing,buyer=self.buyer,amount="10.00",expires_at=timezone.now()+timedelta(hours=24))
        rival=Offer.objects.create(listing=self.listing,buyer=self.rival,amount="11.00",expires_at=timezone.now()+timedelta(hours=24))
        transaction=accept(offer,self.seller)
        self.assertEqual(transaction.status,"PAYMENT_PENDING_DEMO")
        rival.refresh_from_db();self.assertEqual(rival.status,Offer.DECLINED)
        with self.assertRaises(ValueError): accept(offer,self.seller)

    def test_http_accept_replay_creates_zero_extra_transactions(self):
        offer=Offer.objects.create(listing=self.listing,buyer=self.buyer,amount="10.00",expires_at=timezone.now()+timedelta(hours=24))
        self.client.force_login(self.seller.user)
        first=self.client.post(f"/api/v1/offers/{offer.id}/accept","{}",content_type="application/json",HTTP_IDEMPOTENCY_KEY="accept-replay")
        replay=self.client.post(f"/api/v1/offers/{offer.id}/accept","{}",content_type="application/json",HTTP_IDEMPOTENCY_KEY="accept-replay")
        conflict=self.client.post(f"/api/v1/offers/{offer.id}/accept",'{"unexpected":"different"}',content_type="application/json",HTTP_IDEMPOTENCY_KEY="accept-replay")
        self.assertEqual(first.json(),replay.json())
        self.assertEqual(conflict.status_code,409)
        self.assertEqual(MarketplaceTransaction.objects.filter(listing=self.listing).count(),1)

    def test_decline_is_locked_pending_only_and_notifies_actual_proposer(self):
        offer=Offer.objects.create(listing=self.listing,buyer=self.buyer,proposer=self.buyer,recipient=self.seller,amount="10.00",expires_at=timezone.now()+timedelta(hours=24))
        result=decline(offer,self.seller)
        self.assertEqual(result.status,Offer.DECLINED)
        self.assertTrue(Notification.objects.filter(profile=self.buyer,kind="offer_declined").exists())
        self.assertTrue(AuditEvent.objects.filter(action="offer_declined",target_id=str(offer.id)).exists())
        with self.assertRaises(ValueError): decline(result,self.seller)

    def test_alternating_counter_notifies_the_new_recipient(self):
        offer=Offer.objects.create(listing=self.listing,buyer=self.buyer,proposer=self.buyer,recipient=self.seller,amount="10.00",expires_at=timezone.now()+timedelta(hours=24))
        seller_counter=counter(offer,self.seller,"12.00")
        buyer_counter=counter(seller_counter,self.buyer,"11.00")
        self.assertEqual(buyer_counter.recipient,self.seller)
        self.assertTrue(Notification.objects.filter(profile=self.seller,kind="counter_offer").exists())
