from django.contrib import admin
from . import models
for model in (models.Profile,models.Follow,models.Post,models.WatchItem,models.Listing,models.Offer,models.MarketplaceTransaction,models.Review,models.Notification,models.Report): admin.site.register(model)

@admin.register(models.AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    readonly_fields=("actor","action","target_type","target_id","created_at")
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
