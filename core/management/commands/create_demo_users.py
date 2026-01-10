# core/management/commands/create_demo_users.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

class Command(BaseCommand):
    help = 'Creates demo users for Finance Tracker'

    def handle(self, *args, **options):
        # Demo user
        try:
            user = User.objects.get(username='demo')
        except ObjectDoesNotExist:
            user = User.objects.create_user(username='demo', password='1234')
            self.stdout.write(self.style.SUCCESS('Created demo user: demo/1234'))

        # Admin user  
        try:
            user = User.objects.get(username='admin')
        except ObjectDoesNotExist:
            user = User.objects.create_user(username='admin', password='1234')
            self.stdout.write(self.style.SUCCESS('Created admin user: admin/1234'))
