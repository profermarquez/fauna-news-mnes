
import os
from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'dev-secret-key-change-me'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'scraper',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'fauna_news.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'fauna_news.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'es-ar'
TIME_ZONE = 'America/Argentina/Cordoba'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SCRAPER_KEYWORDS = [
    'avistamiento', 'avistamientos', 'fauna', 'animal', 'puma', 'yaguareté',
    'serpiente', 'yarará', 'carpincho', 'mono', 'águila', 'ave', 'yacaré',
    'cocodrilo', 'lechuza', 'zorro', 'ocelote', 'felino', 'tapir', 'anta',
    'oso hormiguero'
]

SCRAPER_SOURCES = [
    {"name": "Misiones Online", "url": "https://www.misionesonline.net/"},
    {"name": "El Territorio", "url": "https://www.elterritorio.com.ar/"},
    {"name": "Primera Edición", "url": "https://www.primeraedicion.com.ar/"},
    {"name": "Noticias del 6", "url": "https://noticiasdel6.com/"},
]

_src_env = os.getenv("DJANGO_SCRAPER_SOURCES_JSON")
if _src_env:
    try:
        SCRAPER_SOURCES = json.loads(_src_env)
    except Exception:
        pass
