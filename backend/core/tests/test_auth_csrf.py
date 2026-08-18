import json
from django.test import Client, TestCase
class AuthCsrfTests(TestCase):
 def test_meta_is_demo_only(self):
  response=self.client.get("/api/v1/meta");self.assertEqual(response.status_code,200);self.assertTrue(response.json()["non_binding"])
 def test_registration_requires_adult_acknowledgement(self):
  response=self.client.post("/api/v1/auth/register",data='{"username":"a","password":"p"}',content_type="application/json");self.assertEqual(response.status_code,400)
  self.assertEqual(self.client.post("/api/v1/auth/login",data="{",content_type="application/json").status_code,400)
 def test_enforced_csrf_rejects_then_accepts_local_registration(self):
  client=Client(enforce_csrf_checks=True)
  payload=json.dumps({"username":"adultdemo","password":"a-safe-local-password-123","isAdult":True})
  self.assertEqual(client.post("/api/v1/auth/register",payload,content_type="application/json").status_code,403)
  token=client.get("/api/v1/auth/csrf").json()["csrfToken"]
  self.assertEqual(client.post("/api/v1/auth/register",payload,content_type="application/json",HTTP_X_CSRFTOKEN=token).status_code,201)
 def test_authentication_rotates_and_returns_csrf_tokens(self):
  client=Client(enforce_csrf_checks=True); token=client.get("/api/v1/auth/csrf").json()["csrfToken"]
  payload=json.dumps({"username":"rotate-demo","password":"a-safe-local-password-456","isAdult":True})
  registered=client.post("/api/v1/auth/register",payload,content_type="application/json",HTTP_X_CSRFTOKEN=token).json()
  self.assertTrue(registered["authenticated"]);self.assertNotEqual(token,registered["csrfToken"])
  logged_out=client.post("/api/v1/auth/logout",content_type="application/json",HTTP_X_CSRFTOKEN=registered["csrfToken"]).json()
  self.assertFalse(logged_out["authenticated"]);self.assertNotEqual(registered["csrfToken"],logged_out["csrfToken"])
