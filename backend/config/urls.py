from django.contrib import admin
from django.conf import settings
from django.urls import include, path

urlpatterns = [path("api/v1/", include("core.urls"))]
if getattr(settings, "ADMIN_ENABLED", True):
    urlpatterns.insert(0, path("admin/", admin.site.urls))
