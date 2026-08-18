import json
from django.contrib.auth.models import User
from django.test import TestCase
from core.models import AuditEvent, Profile, Report
from django.core.exceptions import ValidationError
from django.contrib import admin

class ModerationTests(TestCase):
    def setUp(self):
        user=User.objects.create_user("moderator",password="safe-pass-123",is_staff=True)
        self.profile=Profile.objects.create(user=user,username="moderator")
        self.client.force_login(user)

    def test_staff_resolution_has_append_only_safe_audit_event(self):
        report=Report.objects.create(reporter=self.profile,reason="synthetic")
        response=self.client.post(f"/api/v1/reports/{report.id}/resolve",json.dumps({"status":"RESOLVED","resolution":"Local demo handled."}),content_type="application/json")
        self.assertEqual(response.status_code,200)
        report.refresh_from_db();self.assertEqual(report.status,"RESOLVED")
        self.assertTrue(AuditEvent.objects.filter(action="report_moderated",target_id=str(report.id)).exists())

    def test_audit_events_cannot_be_deleted_through_model_or_queryset(self):
        event=AuditEvent.objects.create(actor=self.profile,action="synthetic",target_type="Report",target_id="1")
        with self.assertRaises(ValidationError): event.delete()
        with self.assertRaises(ValidationError): AuditEvent.objects.filter(pk=event.pk).delete()
        with self.assertRaises(ValidationError): AuditEvent.objects.filter(pk=event.pk).update(action="changed")
        event.action="changed"
        with self.assertRaises(ValidationError): AuditEvent.objects.bulk_update([event],["action"])
        event.refresh_from_db();self.assertEqual(event.action,"synthetic")
        self.assertFalse(admin.site._registry[AuditEvent].has_delete_permission(None,event))
