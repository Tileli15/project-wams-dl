# ============================================================
# settings_production.py
# أضف هذا الملف لمشروعك، أو ادمجه مع settings.py الحالي
# ============================================================
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# الإعدادات الأساسية
# ============================================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'change-me-in-production')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',')

# ============================================================
# قاعدة البيانات - PostgreSQL بدلاً من SQLite
# (SQLite لا تدعم عدة containers في نفس الوقت)
# ============================================================
DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # Parse DATABASE_URL automatically
    import re
    match = re.match(
        r'postgresql://(?P<user>[^:]+):(?P<password>[^@]+)@(?P<host>[^:]+):(?P<port>\d+)/(?P<name>.+)',
        DATABASE_URL
    )
    if match:
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': match.group('name'),
                'USER': match.group('user'),
                'PASSWORD': match.group('password'),
                'HOST': match.group('host'),
                'PORT': match.group('port'),
                # Connection pooling - مهم لعدة replicas
                'CONN_MAX_AGE': 60,
                'OPTIONS': {
                    'connect_timeout': 10,
                }
            }
        }
else:
    # Fallback للـ SQLite في بيئة التطوير فقط
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# ============================================================
# Static Files - WhiteNoise يخدمها مباشرة
# ============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # أضف هذا السطر
    # ... باقي الـ middleware
]

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# ============================================================
# Session - مهم لعدة replicas (لا تستخدم session محلية)
# ============================================================
# مع عدة containers، يجب أن تكون الـ sessions في قاعدة البيانات
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 86400  # 24 ساعة

# ============================================================
# Health Check URL - يستخدمه Traefik و Consul
# ============================================================
# أضف هذا في urls.py:
#
# from django.http import JsonResponse
# urlpatterns = [
#     path('health/', lambda r: JsonResponse({'status': 'ok', 'service': 'ai_analysis'})),
#     ...
# ]

# ============================================================
# Logging
# ============================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}
