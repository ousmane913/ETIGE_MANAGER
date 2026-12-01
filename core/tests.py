import os
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase


class LoginSecurityTests(TestCase):
    def test_login_page_does_not_create_default_superuser(self):
        response = self.client.get('/connexion/')

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(is_superuser=True).exists())

    def test_login_page_does_not_reset_existing_admin_password(self):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='secure-existing-password',
        )

        response = self.client.get('/connexion/')

        admin.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(admin.check_password('secure-existing-password'))
        self.assertFalse(admin.check_password('admin'))


class CreateSuperuserCommandTests(TestCase):
    def test_command_requires_a_password_from_environment(self):
        with patch.dict(os.environ, {'DJANGO_SUPERUSER_PASSWORD': ''}):
            with self.assertRaises(CommandError):
                call_command('create_superuser')

        self.assertFalse(User.objects.filter(username='admin').exists())

    def test_command_rejects_the_weak_default_password(self):
        with patch.dict(os.environ, {'DJANGO_SUPERUSER_PASSWORD': 'admin'}):
            with self.assertRaises(CommandError):
                call_command('create_superuser')

        self.assertFalse(User.objects.filter(username='admin').exists())

    def test_command_replaces_legacy_default_password(self):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin',
        )

        with patch.dict(os.environ, {'DJANGO_SUPERUSER_PASSWORD': 'new-secret-password'}):
            call_command('create_superuser')

        admin.refresh_from_db()
        self.assertTrue(admin.check_password('new-secret-password'))
        self.assertFalse(admin.check_password('admin'))
