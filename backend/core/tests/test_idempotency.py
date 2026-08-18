import json
from django.contrib.auth.models import User
from django.test import TestCase
from core.models import Post, Profile

class IdempotencyTests(TestCase):
    def setUp(self):
        user=User.objects.create_user("idem",password="safe-pass-123")
        Profile.objects.create(user=user,username="idem")
        self.client.force_login(user)

    def test_replay_and_conflict_do_not_change_post_count(self):
        headers={"HTTP_IDEMPOTENCY_KEY":"post-replay"}
        first=self.client.post("/api/v1/posts",json.dumps({"body":"one"}),content_type="application/json",**headers)
        again=self.client.post("/api/v1/posts",json.dumps({"body":"one"}),content_type="application/json",**headers)
        conflict=self.client.post("/api/v1/posts",json.dumps({"body":"two"}),content_type="application/json",**headers)
        self.assertEqual(first.json(),again.json())
        self.assertEqual(conflict.status_code,409)
        self.assertEqual(Post.objects.count(),1)

    def test_same_key_is_scoped_to_the_endpoint_operation(self):
        headers={"HTTP_IDEMPOTENCY_KEY":"shared-key"}
        post=self.client.post("/api/v1/posts",json.dumps({"body":"one"}),content_type="application/json",**headers)
        watch=self.client.post("/api/v1/watches",json.dumps({"brand":"A","model":"B"}),content_type="application/json",**headers)
        self.assertEqual(post.status_code,201);self.assertEqual(watch.status_code,201)
