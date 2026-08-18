from .models import Follow

def is_owner(profile, viewer):
    return bool(viewer.is_authenticated and profile.user_id == viewer.id)

def is_follower(profile, viewer):
    return bool(viewer.is_authenticated and Follow.objects.filter(
        from_profile__user=viewer, to_profile=profile, status=Follow.ACCEPTED
    ).exists())

def can_view(profile, viewer):
    """Profile visibility is independent from collection visibility."""
    if is_owner(profile, viewer):
        return True
    return profile.profile_visibility in {"PUBLIC", "PARTIAL"} or is_follower(profile, viewer)

def can_view_collection(profile, viewer):
    """A collection's shell may be public without exposing private watches."""
    if is_owner(profile, viewer):
        return True
    if profile.collection_visibility == "PUBLIC":
        return True
    if profile.collection_visibility == "PARTIAL":
        return True
    return profile.collection_visibility == "FOLLOWERS" and is_follower(profile, viewer)

def can_view_watch(watch, viewer):
    if is_owner(watch.profile, viewer):
        return True
    if not watch.is_visible:
        return False
    visibility=watch.profile.collection_visibility
    if visibility in {"PUBLIC", "PARTIAL"}:
        return bool(watch.is_public)
    return visibility == "FOLLOWERS" and is_follower(watch.profile, viewer)

def require_owner(instance, profile):
    return getattr(instance, "profile_id", getattr(instance, "seller_id", None)) == profile.id
