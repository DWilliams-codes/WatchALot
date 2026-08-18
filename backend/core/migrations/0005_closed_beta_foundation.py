from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies=[("core","0004_watch_item_owner_metadata")]
    operations=[
      migrations.CreateModel(name="BetaInvite",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("token_digest",models.CharField(max_length=64,unique=True)),("expires_at",models.DateTimeField()),("used_at",models.DateTimeField(blank=True,null=True)),("created_at",models.DateTimeField(auto_now_add=True))]),
      migrations.CreateModel(name="ThrottleBucket",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("scope",models.CharField(max_length=40)),("key_digest",models.CharField(max_length=64)),("window_started",models.DateTimeField()),("count",models.PositiveIntegerField(default=0))]),
      migrations.AddConstraint(model_name="throttlebucket",constraint=models.UniqueConstraint(fields=("scope","key_digest","window_started"),name="unique_throttle_bucket")),
    ]
