from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from core.models import Follow, Listing, Profile, WatchItem, WatchPhoto

class PrivacyTests(TestCase):
    def setUp(self):
        owner=User.objects.create_user("private-owner",password="safe-pass-123")
        visitor=User.objects.create_user("private-visitor",password="safe-pass-123")
        self.owner=Profile.objects.create(user=owner,username="private-owner",profile_visibility="PRIVATE",collection_visibility="PRIVATE")
        self.visitor=Profile.objects.create(user=visitor,username="private-visitor")
        self.watch=WatchItem.objects.create(profile=self.owner,brand="Hidden",model="Watch",is_public=False)
        self.client.force_login(visitor)

    def test_private_profile_collection_search_and_media_are_hidden(self):
        self.assertEqual(self.client.get("/api/v1/profiles/private-owner").status_code,404)
        self.assertEqual(self.client.get("/api/v1/collections/private-owner").status_code,404)
        self.assertEqual(self.client.get("/api/v1/search?q=Hidden").json()["watches"],[])
        Follow.objects.create(from_profile=self.visitor,to_profile=self.owner,status=Follow.ACCEPTED)
        self.assertEqual(self.client.get("/api/v1/collections/private-owner").status_code,404)

    def test_partial_only_exposes_public_items_across_collection_search_and_listing(self):
        self.owner.profile_visibility="PUBLIC";self.owner.collection_visibility="PARTIAL";self.owner.save()
        self.watch.is_public=True;self.watch.save()
        hidden=WatchItem.objects.create(profile=self.owner,brand="Hidden",model="Private",is_public=False)
        Listing.objects.create(watch=self.watch,seller=self.owner,asking_price="10")
        Listing.objects.create(watch=hidden,seller=self.owner,asking_price="11")
        collection=self.client.get("/api/v1/collections/private-owner").json()
        self.assertEqual([item["brand"] for item in collection],["Hidden"])
        search=self.client.get("/api/v1/search?q=Hidden").json()
        self.assertEqual(len(search["watches"]),1);self.assertEqual(len(search["listings"]),1)
        photo=WatchPhoto.objects.create(watch=self.watch,file=SimpleUploadedFile("public.jpg",b"\xff\xd8\xffdemo",content_type="image/jpeg"))
        self.assertEqual(self.client.get(f"/api/v1/watch-photos/{photo.id}").status_code,200)
        private_photo=WatchPhoto.objects.create(watch=hidden,file=SimpleUploadedFile("private.jpg",b"\xff\xd8\xffdemo",content_type="image/jpeg"))
        self.assertEqual(self.client.get(f"/api/v1/watch-photos/{private_photo.id}").status_code,404)

    def test_public_profile_private_collection_is_not_inherited_by_followers(self):
        self.owner.profile_visibility="PUBLIC";self.owner.collection_visibility="PRIVATE";self.owner.save()
        self.watch.is_public=True;self.watch.save()
        Follow.objects.create(from_profile=self.visitor,to_profile=self.owner,status=Follow.ACCEPTED)
        self.assertEqual(self.client.get("/api/v1/profiles/private-owner").status_code,200)
        self.assertEqual(self.client.get("/api/v1/collections/private-owner").status_code,404)

    def test_followers_collection_requires_accepted_follow_and_can_include_private_item(self):
        self.owner.collection_visibility="FOLLOWERS";self.owner.profile_visibility="FOLLOWERS";self.owner.save()
        self.assertEqual(self.client.get("/api/v1/collections/private-owner").status_code,404)
        Follow.objects.create(from_profile=self.visitor,to_profile=self.owner,status=Follow.ACCEPTED)
        self.assertEqual(len(self.client.get("/api/v1/collections/private-owner").json()),1)
