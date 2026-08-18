from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from core.providers.registry import get_registry
from pathlib import Path
class ProviderIsolationTests(SimpleTestCase):
 def test_only_demo_registry_exists(self): self.assertEqual(get_registry()["payment"].mode,"demo")
 def test_non_demo_is_blocked(self):
  with self.assertRaises(ImproperlyConfigured):get_registry("live")
 def test_every_protocol_is_local_and_provider_source_has_no_network_client(self):
  registry=get_registry()
  self.assertTrue(registry["payment"].confirm_demo()["confirmed"])
  self.assertTrue(registry["shipping"].confirm_signed_delivery_demo()["signedDelivery"])
  self.assertFalse(registry["identity"].status()["available"])
  self.assertTrue(registry["identification"].identify()["disabled"])
  self.assertTrue(registry["valuation"].estimate()["disabled"])
  self.assertFalse(registry["watch_authentication"].status()["available"])
  self.assertEqual(registry["external_market"].search()["results"],[])
  self.assertFalse(registry["outbound_notification"].send()["sent"])
  text=(Path(__file__).parents[1]/"providers"/"demo.py").read_text(encoding="utf-8").lower()
  self.assertNotIn("requests",text);self.assertNotIn("socket",text);self.assertNotIn("http://",text)
