INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'dms',
    'crispy_forms',
    'crispy_bootstrap5',
    'channels',
    'auditlog',
]

# ===================== EMAIL (Gmail) =====================
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your_email@gmail.com'          # ← CHANGE
EMAIL_HOST_PASSWORD = 'your_app_password'         # ← Use Gmail App Password
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ===================== CELERY =====================
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/1'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# ===================== CHANNELS (Real-time Chat) =====================
ASGI_APPLICATION = 'paperless_dms.asgi.application'
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [("127.0.0.1", 6379)],
        },
    },
}

# ===================== AUDITLOG =====================
AUDITLOG_INCLUDE_ALL_MODELS = True

MIDDLEWARE = [
    'auditlog.middleware.AuditlogMiddleware',
]

# Login settings for "Remember Me"
SESSION_COOKIE_AGE = 1209600  # 14 days when remember me checked