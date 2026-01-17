from django.apps import AppConfig

class SmartFarmingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.smart_farming'

    # ❌ এখানে কোনো মডেল ইমপোর্ট করবেন না (Do not import models here)