from django.apps import AppConfig

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'  # MUST match the directory path
    label = 'users'      # Keeps the label simple for AUTH_USER_MODEL