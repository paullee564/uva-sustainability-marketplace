from django.apps import AppConfig
from django.contrib.auth.models import Group

class MarketplaceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'marketplace'

    def ready(self):
        Group.objects.get_or_create(name = 'Regular_User')
        Group.objects.get_or_create(name = 'Admin')
