import os
from pathlib import Path
import ssl
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ==================================================
# CORE
# ==================================================
SECRET_KEY = os.getenv("SECRET_KEY", "unsafe-dev-key")
DEBUG = os.getenv("DEBUG", "False") == "True"

ALLOWED_HOSTS = ['*']

CSRF_TRUSTED_ORIGINS = os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

BASE_DIR = Path(__file__).resolve().parent.parent

# ✅ BERT মডেলের পাথ এখানে ডিফাইন করুন
# settings.py এর শেষে যুক্ত করুন
BERT_MODEL_PATH = os.path.join(BASE_DIR, 'robust_bangla_bert')
# ==================================================
# APPLICATIONS
# ==================================================
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'apps.users',
    'apps.finance',
    'apps.community',
    'apps.smart_farming',
    'apps.chatbot',
]

# ==================================================
# MIDDLEWARE
# ==================================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.users.middleware.BanCheckMiddleware', 
]
# ==================================================
ROOT_URLCONF = 'config.urls'

# ==================================================
# TEMPLATES
# ==================================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.chatbot.context_processors.chat_widget_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ==================================================
# DATABASE
# ==================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT'),
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# ==================================================
# AUTH
# ==================================================
AUTH_USER_MODEL = 'users.CustomUser'

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'user_dashboard'
LOGOUT_REDIRECT_URL = 'login'

# ==================================================
# INTERNATIONALIZATION
# ==================================================
LANGUAGE_CODE = 'bn'
TIME_ZONE = 'Asia/Dhaka'

USE_I18N = True
USE_TZ = False

from django.utils.translation import gettext_lazy as _

LANGUAGES = [
    ('bn', _('Bengali')),
    ('en', _('English')),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

# ==================================================
# STATIC & MEDIA
# ==================================================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# ==================================================
# EMAIL
# ==================================================
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.hostinger.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USE_TLS = True       # always TLS on Windows Server
EMAIL_USE_SSL = False
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
EMAIL_SSL_CONTEXT = ssl._create_unverified_context()
ssl._create_default_https_context = ssl._create_unverified_context
# ==================================================
# SECURITY (SAFE DEFAULTS FOR DEV + NGROK)
# ==================================================
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG

# ==================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'



LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django.core.mail': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}


# ==========================================
# JAZZMIN SETTINGS (Admin Dashboard UI)
# ==========================================
JAZZMIN_SETTINGS = {
    # সাইটের টাইটেল
    "site_title": "AgroAI Admin",
    "site_header": "AgroAI Dashboard",
    "site_brand": "AgroAI System",
    "welcome_sign": "Welcome to AgroAI Administration",
    "copyright": "AgroAI Ltd",
    
    # ইউজার মেনু
    "show_ui_builder": False,
    "user_avatar": None,

    # সাইডবার এবং নেভিগেশন
    "topmenu_links": [
        {"name": "Home",  "url": "admin:index", "permissions": ["auth.view_user"]},
        {"name": "Visit Site", "url": "/"},
    ],
    
    # অ্যাপ আইকন কনফিগারেশন (FontAwesome Icons)
    "icons": {
        "auth": "fas fa-users-cog",
        "users.CustomUser": "fas fa-user",
        
        "community.Post": "fas fa-newspaper",
        "community.Comment": "fas fa-comments",
        "community.AbusiveLog": "fas fa-exclamation-triangle",
        
        "smart_farming.Crop": "fas fa-seedling",
        "smart_farming.AIModel": "fas fa-brain",
        "smart_farming.DetectionReport": "fas fa-notes-medical",
        
        "finance.Transaction": "fas fa-money-bill-wave",
        
        "chatbot.ChatLog": "fas fa-robot",
    },
    
    # অর্ডার (কোন অ্যাপ আগে দেখাবে)
    "order_with_respect_to": ["users", "smart_farming", "community", "finance", "chatbot"],

    # কাস্টম স্টাইল
    "custom_css": None,
    "custom_js": None,
}

JAZZMIN_UI_TWEAKS = {
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-success",
    "accent": "accent-teal",
    "navbar": "navbar-dark",
    "no_navbar_border": False,
    "navbar_fixed": False,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar_fixed": True,
    "sidebar": "sidebar-dark-success",
    "sidebar_nav_small_text": False,
    "theme": "flatly",
    "dark_mode_theme": None,
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success"
    }
}
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
