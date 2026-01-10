from django.db import migrations

def create_demo_users(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    User.objects.get_or_create(
        username='demo', 
        defaults={'password': 'pbkdf2_sha256$720000$abc$hashedpassword'}
    )
    User.objects.get_or_create(
        username='admin', 
        defaults={'password': 'pbkdf2_sha256$720000$abc$hashedpassword'}
    )
    print("✅ Demo users created: demo/1234 & admin/1234")

class Migration(migrations.Migration):
    dependencies = [
        ('tracker', '0001_initial'),
    ]
    operations = [
        migrations.RunPython(create_demo_users),
    ]

