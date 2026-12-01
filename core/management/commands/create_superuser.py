import os
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crée ou met à jour le super-utilisateur depuis les variables d'environnement."

    def handle(self, *args, **kwargs):
        username = os.getenv('DJANGO_SUPERUSER_USERNAME', 'admin')
        email = os.getenv('DJANGO_SUPERUSER_EMAIL', 'admin@etige.ci')
        password = os.getenv('DJANGO_SUPERUSER_PASSWORD')
        if not password:
            raise CommandError('DJANGO_SUPERUSER_PASSWORD must be set.')
        try:
            validate_password(password, User(username=username, email=email))
        except ValidationError as error:
            raise CommandError('; '.join(error.messages)) from error

        user = User.objects.filter(username=username).first()
        if user:
            if not user.is_superuser:
                raise CommandError(
                    f"User '{username}' exists but is not a superuser."
                )
            if user.check_password('admin'):
                user.set_password(password)
                user.save(update_fields=['password'])
                self.stdout.write(self.style.SUCCESS(
                    f"Default password for super-user '{username}' was replaced."
                ))
            else:
                self.stdout.write(
                    f"Super-user '{username}' already exists; leaving it unchanged."
                )
            return

        User.objects.create_superuser(username, email, password)
        self.stdout.write(self.style.SUCCESS(
            f"Super-utilisateur '{username}' créé avec succès."
        ))
