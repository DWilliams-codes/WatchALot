from django.db import migrations, models
import django.db.models.deletion

def populate(apps, schema_editor):
    Profile=apps.get_model("core","Profile"); Offer=apps.get_model("core","Offer")
    for profile in Profile.objects.all():
        profile.profile_visibility=profile.visibility
        profile.collection_visibility=profile.visibility
        profile.save(update_fields=["profile_visibility","collection_visibility"])
    for offer in Offer.objects.all():
        offer.proposer=offer.buyer; offer.recipient=offer.listing.seller; offer.direction="BUYER_TO_SELLER"; offer.save(update_fields=["proposer","recipient","direction"])

class Migration(migrations.Migration):
    dependencies=[("core","0002_listing_aftermarket_disclosure_and_more")]
    operations=[
      migrations.AddField(model_name="profile",name="profile_visibility",field=models.CharField(default="PUBLIC",max_length=12)),
      migrations.AddField(model_name="profile",name="collection_visibility",field=models.CharField(default="PUBLIC",max_length=12)),
      migrations.AddField(model_name="offer",name="proposer",field=models.ForeignKey(null=True,on_delete=django.db.models.deletion.CASCADE,related_name="proposed_offers",to="core.profile")),
      migrations.AddField(model_name="offer",name="recipient",field=models.ForeignKey(null=True,on_delete=django.db.models.deletion.CASCADE,related_name="received_offers",to="core.profile")),
      migrations.AddField(model_name="offer",name="direction",field=models.CharField(default="BUYER_TO_SELLER",max_length=20)),
      migrations.AddField(model_name="marketplacetransaction",name="provider_result",field=models.JSONField(default=dict)),
      migrations.AddField(model_name="idempotencyrecord",name="operation",field=models.CharField(default="legacy",max_length=160)),
      migrations.RunPython(populate,migrations.RunPython.noop),
      migrations.RemoveConstraint(model_name="idempotencyrecord",name="unique_idempotency_key"),
      migrations.AddConstraint(model_name="idempotencyrecord",constraint=models.UniqueConstraint(fields=("profile","operation","key"),name="unique_idempotency_operation_key")),
    ]
