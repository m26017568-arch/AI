"""Django settings for frame and form."""
import os
from pathlib import Path
from urllib.parse import urlparse

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env locally without overriding environment variables set by Vercel
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("true", "1", "yes", "on")


SECRET_KEY = os.getenv("SECRET_KEY", "").strip()
DEBUG = env_bool("DEBUG", default=False)
ON_VERCEL = bool(os.getenv("VERCEL"))

if not SECRET_KEY:
    if DEBUG or os.getenv("USE_SQLITE_FOR_TESTS") == "1":
        SECRET_KEY = "local-dev-only-change-me-in-env-file"
    else:
        raise ImproperlyConfigured(
            "SECRET_KEY is missing. Add SECRET_KEY to your .env file (or Vercel Environment Variables)."
        )

ALLOWED_HOSTS = [
    ".vercel.app",
    "localhost",
    "127.0.0.1",
]
extra_hosts = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "").split(",") if h.strip()]
ALLOWED_HOSTS.extend(extra_hosts)
if ON_VERCEL:
    vercel_url = os.getenv("VERCEL_URL", "").strip()
    if vercel_url and vercel_url not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(vercel_url)

CSRF_TRUSTED_ORIGINS = [
    "https://*.vercel.app",
]
for host in extra_hosts:
    if host.startswith(("http://", "https://")):
        CSRF_TRUSTED_ORIGINS.append(host)
    else:
        CSRF_TRUSTED_ORIGINS.append(f"https://{host}")
if DEBUG:
    CSRF_TRUSTED_ORIGINS.extend(["http://127.0.0.1:8000", "http://localhost:8000"])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "store",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "frame_and_form.urls"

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
                "store.context_processors.store_context",
            ],
        },
    },
]

WSGI_APPLICATION = "frame_and_form.wsgi.application"

# Database configuration: Supabase Postgres via DATABASE_URL (Transaction Pooler)
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

if DATABASE_URL:
    parsed = urlparse(DATABASE_URL)
    is_local_pg = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    has_sslmode = "sslmode=" in (parsed.query or "")
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=0,  # Required for Supabase Transaction Pooler / serverless
            conn_health_checks=True,
            ssl_require=(not is_local_pg and not has_sslmode),
        )
    }
    # CRITICAL for Supabase Transaction Pooler (Supavisor / PgBouncer transaction mode)
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
elif os.getenv("USE_SQLITE_FOR_TESTS") == "1":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured(
        "DATABASE_URL is not set. Paste your Supabase Postgres transaction pooler URL "
        "into the .env file (DATABASE_URL=...) or Vercel Environment Variables."
    )

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.validators.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.validators.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.validators.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.validators.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}
WHITENOISE_USE_FINDERS = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Session & cart settings
CART_SESSION_ID = "frame_and_form_cart"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 14  # 14 days
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

# Production hardening (safe for both Vercel HTTPS and local testing)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if ON_VERCEL:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
elif not DEBUG:
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"

# Store metadata
STORE_NAME = "frame and form"
STORE_CURRENCY = "PKR"
