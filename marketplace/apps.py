from django.apps import AppConfig
from django.contrib.auth.models import Group
from django.db.models.signals import post_migrate


class MarketplaceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'marketplace'

    def ready(self):
        post_migrate.connect(create_user_roles, sender=self)
    
def create_user_roles(sender, **kwargs):
    Group.objects.get_or_create(name='Regular_User')
    Group.objects.get_or_create(name='Moderator')
