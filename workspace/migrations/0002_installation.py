from django.db import migrations, models
def seed(apps, schema_editor):
    Installation = apps.get_model("workspace","Installation")
    User = apps.get_model("auth","User")
    Installation.objects.create(pk=1,initialized=User.objects.exists())
class Migration(migrations.Migration):
    dependencies=[("workspace","0001_initial")]
    operations=[
        migrations.CreateModel(name="Installation",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("initialized",models.BooleanField(default=False))]),
        migrations.RunPython(seed,migrations.RunPython.noop),
    ]
