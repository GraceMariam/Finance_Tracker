from django.db import migrations

def create_demo_users(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    
    # demo user - PIN 1234 (properly hashed)
    demo_user, created = User.objects.get_or_create(
        username='demo',
        defaults={
            'first_name': 'Demo',
            'last_name': 'User',
            'email': 'demo@example.com',
            'is_active': True,
            'is_staff': True,  # Admin access
            'password': make_password('1234')  # ✅ CORRECT HASHING
        }
    )
    
    # admin user - PIN 1234 (properly hashed)
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'first_name': 'Admin',
            'last_name': 'User',
            'email': 'admin@example.com',
            'is_active': True,
            'is_staff': True,
            'is_superuser': True,  # Full admin
            'password': make_password('1234')
        }
    )
    
    print(f"✅ Demo created: {created} | Admin created: {created}")

def make_password(password):
    from django.contrib.auth.hashers import make_password
    return make_password(password)

class Migration(migrations.Migration):
    dependencies = [
        ('tracker', '0001_initial'),
    ]
    operations = [
        migrations.RunPython(create_demo_users),
    ]
