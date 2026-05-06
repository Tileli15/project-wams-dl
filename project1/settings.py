"""
Django settings for project1 project.
"""

from pathlib import Path
import os
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-7d*$q)-!dqyw0=j_#w@u32y2mp+bplj6rq4@ac5f5bhx7y(i%4')

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts.apps.AccountsConfig',
    "dashboard.apps.DashboardConfig",
    "appointments.apps.AppointmentsConfig",
    "patients.apps.PatientsConfig",
    "ai_analysis.apps.AiAnalysisConfig",
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # يجب أن يكون ثاني middleware بعد SecurityMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'project1.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'project1.wsgi.application'

# ===== قاعدة البيانات =====
# إذا وُجد DATABASE_URL في البيئة (Docker) استخدمه، وإلا SQLite للتطوير
DATABASES = {
    'default': dj_database_url.config(
        default=f'sqlite:///{BASE_DIR / "db.sqlite3"}',
        conn_max_age=600,
        conn_health_checks=True,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LOGIN_REDIRECT_URL = "/dashboard/doctor/"
LOGIN_URL = '/login/'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ===== الملفات الثابتة (Static Files) =====
STATIC_URL = '/static/'

# مجلد الإخراج الذي يجمع فيه collectstatic كل الملفات
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# مجلدات المصدر — حذفنا project1/static لأن كل تطبيق يعرّف static/ خاصاً به
# أضف هنا فقط إذا كان عندك مجلد static مشترك على مستوى المشروع
STATICFILES_DIRS = []

# WhiteNoise: يضغط الملفات ويضيف hash للاسم لـ caching أفضل
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# WhiteNoise يخدم الملفات من STATIC_ROOT مباشرة
WHITENOISE_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# ===== ملفات الوسائط (Media Files) =====
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'