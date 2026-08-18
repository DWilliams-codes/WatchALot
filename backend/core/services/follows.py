from core.models import Follow, Notification
def request(from_profile, to_profile):
    if from_profile == to_profile:
        raise ValueError("Cannot follow yourself")
    edge,created=Follow.objects.get_or_create(from_profile=from_profile, to_profile=to_profile, defaults={"status": Follow.PENDING if to_profile.profile_visibility in {"FOLLOWERS","PRIVATE"} else Follow.ACCEPTED})
    if created: Notification.objects.create(profile=to_profile,kind="follow_request",body="You received a local demo follow request.")
    return edge
