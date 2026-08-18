from core.models import Notification
def notify(profile, kind, body): return Notification.objects.create(profile=profile, kind=kind, body=body)
