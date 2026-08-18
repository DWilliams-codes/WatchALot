from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from core.models import Profile, WatchItem, WatchPhoto

class CollectionUploadTests(TestCase):
    def setUp(self):
        user=User.objects.create_user("owner",password="safe-pass-123")
        self.profile=Profile.objects.create(user=user,username="owner")
        self.watch=WatchItem.objects.create(profile=self.profile,brand="Demo",model="One",is_public=False)
        self.client.force_login(user)

    def upload(self, key="photo-key", content=b"\xff\xd8\xffdemo"):
        return self.client.post(f"/api/v1/watches/{self.watch.id}/photos",{"photo":SimpleUploadedFile("name.jpg",content,content_type="image/jpeg")},HTTP_IDEMPOTENCY_KEY=key)

    def test_magic_checked_private_photos_are_authorized_and_nosniff(self):
        self.assertEqual(self.upload().status_code,201)
        self.assertEqual(self.upload().status_code,201)
        photo=WatchPhoto.objects.get()
        response=self.client.get(f"/api/v1/watch-photos/{photo.id}")
        self.assertEqual(response["X-Content-Type-Options"],"nosniff")
        other=User.objects.create_user("other",password="safe-pass-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/api/v1/watch-photos/{photo.id}").status_code,404)

    def test_explicit_anonymous_client_can_only_read_public_visible_photo(self):
        self.watch.is_public=True;self.watch.save(update_fields=["is_public"])
        self.assertEqual(self.upload().status_code,201)
        photo=WatchPhoto.objects.get()
        anonymous=Client()
        self.assertEqual(anonymous.get(f"/api/v1/watch-photos/{photo.id}").status_code,200)
        self.assertEqual(anonymous.delete(f"/api/v1/watch-photos/{photo.id}").status_code,404)
        self.assertTrue(WatchPhoto.objects.filter(pk=photo.pk).exists())
        private=WatchItem.objects.create(profile=self.profile,brand="Private",model="One",is_public=False)
        private_photo=WatchPhoto.objects.create(watch=private,file=SimpleUploadedFile("private.jpg",b"\xff\xd8\xffprivate",content_type="image/jpeg"))
        invisible=WatchItem.objects.create(profile=self.profile,brand="Invisible",model="One",is_public=True,is_visible=False)
        invisible_photo=WatchPhoto.objects.create(watch=invisible,file=SimpleUploadedFile("invisible.jpg",b"\xff\xd8\xffinvisible",content_type="image/jpeg"))
        self.assertEqual(anonymous.get(f"/api/v1/watch-photos/{private_photo.id}").status_code,404)
        self.assertEqual(anonymous.get(f"/api/v1/watch-photos/{invisible_photo.id}").status_code,404)

    def test_invalid_magic_and_atomic_limit_are_rejected(self):
        self.assertEqual(self.upload("bad",b"not-an-image").status_code,400)
        for index in range(5): self.assertEqual(self.upload(f"key-{index}",b"\x89PNG\r\n\x1a\nbytes").status_code,201)
        self.assertEqual(self.upload("over-limit").status_code,409)

    def test_same_size_different_photo_content_conflicts(self):
        self.assertEqual(self.upload("content-key",b"\xff\xd8\xffone").status_code,201)
        self.assertEqual(self.upload("content-key",b"\xff\xd8\xfftwo").status_code,409)
