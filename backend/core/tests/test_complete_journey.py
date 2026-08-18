from django.core.management import call_command
from django.test import TestCase
from core.models import AuditEvent, Listing, MarketplaceTransaction, Notification, Offer, Profile, Review

class CompleteJourneyTests(TestCase):
 def test_seed_is_idempotent_and_contains_completed_synthetic_journey(self):
  call_command("seed_demo");call_command("seed_demo")
  transaction=MarketplaceTransaction.objects.get(buyer__username="demo_buyer",seller__username="demo_seller")
  self.assertEqual(transaction.status,"COMPLETED_DEMO")
  self.assertTrue(Review.objects.filter(transaction=transaction).exists())
  self.assertEqual(Profile.objects.filter(username="demo_buyer").count(),1)
  self.assertTrue(transaction.provider_result.get("payment"))
  self.assertTrue(transaction.provider_result.get("shipping"))
  self.assertTrue(transaction.delivered_at and transaction.inspection_deadline)
  self.assertEqual(Listing.objects.get(pk=transaction.listing_id).status,"UNDER_CONTRACT")
  self.assertEqual(Offer.objects.get(pk=transaction.offer_snapshot.get("offer_id", 0)).status,"ACCEPTED") if transaction.offer_snapshot.get("offer_id") else self.assertTrue(Offer.objects.filter(listing=transaction.listing,status="ACCEPTED").exists())
  self.assertTrue(Notification.objects.filter(profile__username="demo_buyer").exists())
  self.assertTrue(AuditEvent.objects.filter(target_id=str(transaction.id)).exists())
