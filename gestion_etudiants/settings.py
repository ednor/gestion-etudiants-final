
import os
import secrets
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


# ==========================================
# CHEMINS DU PROJET
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ==========================================
# SÉCURITÉ ET ENVIRONNEMENT
# ==========================================

DEBUG = os.environ.get(
    "DJANGO_DEBUG", "True"
).strip().lower() in ("true", "1", "yes")


SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = secrets.token_urlsafe(50)
    else:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY doit être définie en production."
        )


ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS",
        "127.0.0.1,localhost"
    ).split(",")
    if host.strip()
]


# Cookies sécurisés en production
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

# Headers de sécurité
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# PythonAnywhere gère la redirection HTTPS
SECURE_SSL_REDIRECT = False

# Pas de HSTS pendant cette phase
SECURE_HSTS_SECONDS = 0

# Réglages supplémentaires
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"


# ==========================================
# APPLICATIONS
# ==========================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "etudiants",
]


# ==========================================
# MIDDLEWARE
# ==========================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


ROOT_URLCONF = "gestion_etudiants.urls"


# ==========================================
# TEMPLATES
# ==========================================

TEMPLATES = [
    {
        "BACKEND": (
            "django.template.backends.django.DjangoTemplates"
        ),
        "DIRS": [
            BASE_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


WSGI_APPLICATION = "gestion_etudiants.wsgi.application"


# ==========================================
# BASE DE DONNÉES SQLITE
# ==========================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "OPTIONS": {
            "timeout": 20,
        },
    }
}


# ==========================================
# VALIDATION DES MOTS DE PASSE
# ==========================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ==========================================
# LOCALISATION
# ==========================================

LANGUAGE_CODE = "fr"

TIME_ZONE = "America/Port-au-Prince"

USE_I18N = True
USE_TZ = True


# ==========================================
# FICHIERS STATIQUES
# ==========================================

STATIC_URL = "static/"

STATIC_ROOT = BASE_DIR / "staticfiles"


# ==========================================
# AUTHENTIFICATION
# ==========================================

LOGIN_URL = "connexion"

LOGIN_REDIRECT_URL = "mon_profil"

LOGOUT_REDIRECT_URL = "connexion"


# ==========================================
# E-MAILS
# ==========================================

# Le projet ne comporte actuellement
# aucune fonctionnalité d'envoi d'e-mails.
# En production, aucun mailer n'est activé.
# Une tentative d'envoi échouera explicitement.

if DEBUG:
    MAILERS = {
        "default": {
            "BACKEND": (
                "django.core.mail.backends.console.EmailBackend"
            ),
        },
    }
else:
    MAILERS = {}


# ==========================================
# CLÉS PRIMAIRES
# ==========================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
