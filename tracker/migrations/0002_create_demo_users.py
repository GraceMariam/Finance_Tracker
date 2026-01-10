from django.db import migrations
from django.contrib.auth.models import User

def create_demo_users(apps, schema_editor):
    User.objects.get_or_create(username='demo', defaults={'password': 'pbkdf2_sha256$720000$abc$hashedpassword'})
    User.objects.get_or_create(username='admin', defaults={'password': 'pbkdf2_sha256$720000$abc$hashedpassword'})

class Migration(migrations.Migration):
    dependencies = [('auth', '0012_alter_user_first_name_max_length')]
    operations = [migrations.RunPython(create_demo_users)]
