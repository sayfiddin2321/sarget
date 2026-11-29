
"""
SargetCRM — Production-ready Django settings.
Domain: sarget.uz
"""

import os
from pathlib import Path

from decouple import Config, RepositoryEnv, RepositoryEmpty
from django.core.exceptions import ImproperlyConfigured
from django.contrib.messages import constants as message_constants


# ============================================================
# BASE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

_env_file = BASE_DIR / ".env"

env = Config(
    RepositoryEnv(str(_env_file))
    if _env_file.exists()
    else RepositoryEmpty()
)


# ============================================================
# SECURITY
# ============================================================

SECRET_KEY = env("DJANGO_SECRET_KEY", default="").strip()

if not SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY sozlanmagan. .env faylini tekshiring."
    )

# Production uchun xavfsiz default: DEBUG=False
DEBUG = env("DJANGO_DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = [
    host.strip()
    for host in env(
        "DJANGO_ALLOWED_HOSTS",
        default="sarget.uz,www.sarget.uz,localhost,127.0.0.1,testserver"
    ).split(",")
    if host.strip()
]

if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS bo'sh bo'lishi mumkin emas."
    )

if not DEBUG and "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "Production ALLOWED_HOSTS ichida '*' ishlatilmaydi."
    )

if not DEBUG:
    if (
        SECRET_KEY.startswith("django-insecure-")
        or SECRET_KEY.lower() in ("change-me", "changeme")
        or len(SECRET_KEY) < 50
    ):
        raise ImproperlyConfigured(
            "Production uchun kuchli va noyob DJANGO_SECRET_KEY kerak."
        )


# ============================================================
# APPLICATIONS
# ============================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "core",
]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "core.permissions.BusinessRoleMiddleware",
    "core.audit.AuditActorMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


ROOT_URLCONF = "sargetcrm.urls"

WSGI_APPLICATION = "sargetcrm.wsgi.application"


# ============================================================
# TEMPLATES
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.role",
            ],
        },
    },
]


# ============================================================
# DATABASE
# ============================================================

DB_ENGINE = env("DB_ENGINE", default="postgresql").strip().lower()

DB_NAME = env("DB_NAME", default="").strip()

if DB_ENGINE in ("postgres", "postgresql"):

    DB_USER = env("DB_USER", default="").strip()
    DB_PASSWORD = env("DB_PASSWORD", default="")
    DB_HOST = env("DB_HOST", default="localhost").strip()

    try:
        DB_PORT = env("DB_PORT", default=5432, cast=int)
        DB_CONN_MAX_AGE = env("DB_CONN_MAX_AGE", default=60, cast=int)
    except ValueError as exc:
        raise ImproperlyConfigured(
            "DB_PORT va DB_CONN_MAX_AGE butun son bo'lishi kerak."
        ) from exc

    if not DB_NAME:
        raise ImproperlyConfigured("DB_NAME sozlanmagan.")

    if not DB_USER:
        raise ImproperlyConfigured("DB_USER sozlanmagan.")

    if not DEBUG and not DB_PASSWORD:
        raise ImproperlyConfigured(
            "Production PostgreSQL uchun DB_PASSWORD kerak."
        )

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": DB_NAME,
            "USER": DB_USER,
            "PASSWORD": DB_PASSWORD,
            "HOST": DB_HOST,
            "PORT": DB_PORT,
            "CONN_MAX_AGE": DB_CONN_MAX_AGE,
            "CONN_HEALTH_CHECKS": True,
        }
    }

elif DB_ENGINE == "sqlite":

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

else:
    raise ImproperlyConfigured(
        "DB_ENGINE faqat sqlite, postgres yoki postgresql bo'lishi mumkin."
    )


# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"
    },
]


# ============================================================
# LANGUAGE AND TIMEZONE
# ============================================================

LANGUAGE_CODE = "uz"

TIME_ZONE = "Asia/Tashkent"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"

STATICFILES_DIRS = (
    [BASE_DIR / "static"]
    if (BASE_DIR / "static").exists()
    else []
)


# ============================================================
# MEDIA FILES
# ============================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# Upload size limits: 5 MB

DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024


# ============================================================
# AUTHENTICATION
# ============================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/login/"

LOGIN_REDIRECT_URL = "/"

LOGOUT_REDIRECT_URL = "/login/"


# ============================================================
# MESSAGES
# ============================================================

MESSAGE_TAGS = {
    message_constants.DEBUG: "debug",
    message_constants.INFO: "info",
    message_constants.SUCCESS: "success",
    message_constants.WARNING: "warning",
    message_constants.ERROR: "danger",
}


# ============================================================
# SESSION SECURITY
# ============================================================

SESSION_COOKIE_AGE = 60 * 60 * 8

SESSION_EXPIRE_AT_BROWSER_CLOSE = False

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SAMESITE = "Lax"


# ============================================================
# DOMAIN AND CSRF
# ============================================================

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in env(
        "DJANGO_CSRF_TRUSTED_ORIGINS",
        default="https://sarget.uz,https://www.sarget.uz"
    ).split(",")
    if origin.strip()
]


# ============================================================
# HTTPS / NGINX PROXY
# ============================================================

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

# SSL sertifikat o'rnatilgandan keyin True bo'ladi.
SECURE_SSL_REDIRECT = env(
    "DJANGO_SECURE_SSL_REDIRECT",
    default=not DEBUG,
    cast=bool,
)

SECURE_HSTS_SECONDS = env(
    "DJANGO_SECURE_HSTS_SECONDS",
    default=0,
    cast=int,
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = env(
    "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=False,
    cast=bool,
)

SECURE_HSTS_PRELOAD = False

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

X_FRAME_OPTIONS = "DENY"

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# ============================================================
# TELEGRAM INTEGRATION
# ============================================================

TELEGRAM_BOT_TOKEN = env(
    "TELEGRAM_BOT_TOKEN",
    default=""
)

TELEGRAM_WEBHOOK_SECRET = env(
    "TELEGRAM_WEBHOOK_SECRET",
    default=""
)

TELEGRAM_STAFF_CHAT_ID = env(
    "TELEGRAM_STAFF_CHAT_ID",
    default=""
)

# Bot hozircha o'chirilgan.
TELEGRAM_BOT_MODE = env(
    "TELEGRAM_BOT_MODE",
    default="disabled"
).strip().lower()

TELEGRAM_PUBLIC_URL = env(
    "TELEGRAM_PUBLIC_URL",
    default=""
).strip().rstrip("/")


# ============================================================
# CRM API
# ============================================================

CRM_API_KEY = env(
    "CRM_API_KEY",
    default=""
)


# ============================================================
# QR CODE VERIFICATION
# ============================================================

QR_VERIFY_BASE_URL = env(
    "QR_VERIFY_BASE_URL",
    default="https://sarget.uz"
).strip().rstrip("/")


# ============================================================
# BACKGROUND JOBS
# ============================================================

CRM_BACKGROUND_JOBS = env(
    "CRM_BACKGROUND_JOBS",
    default=True,
    cast=bool
)
