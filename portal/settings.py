import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.getenv("DOMI_DEV") == "1"
ALLOWED_HOSTS = os.getenv("DOMI_HOSTS", "localhost,127.0.0.1").split(",")
WSGI_APPLICATION = "portal.wsgi.application"
if os.getenv("VERCEL") == "1":
    from django.core.exceptions import ImproperlyConfigured

    if DEBUG or not os.getenv("PGHOST"):
        raise ImproperlyConfigured("Homologação requer PostgreSQL e DOMI_DEV desativado.")
    if os.getenv("VERCEL_URL"):
        ALLOWED_HOSTS.append(os.environ["VERCEL_URL"])
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

ROOT_URLCONF = "portal.urls"
INSTALLED_APPS = ["django.contrib." + name for name in
                  ("admin", "auth", "contenttypes", "sessions", "messages", "staticfiles")]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [BASE_DIR / "templates", BASE_DIR / "web"], "APP_DIRS": True,
              "OPTIONS": {"context_processors": [
                  "django.template.context_processors.request",
                  "django.contrib.auth.context_processors.auth",
                  "django.contrib.messages.context_processors.messages"]}}]
if os.getenv("PGHOST"):
    DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql",
                 "NAME": os.environ["PGDATABASE"], "USER": os.environ["PGUSER"],
                 "PASSWORD": os.environ["PGPASSWORD"], "HOST": os.environ["PGHOST"],
                 "PORT": os.getenv("PGPORT", "5432"),
                 "OPTIONS": {"sslmode": os.getenv("PGSSLMODE", "require")}}}
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "local.sqlite3"}}
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "web"]
STATIC_ROOT = BASE_DIR / "static_build"
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_TZ = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG
LOGIN_REDIRECT_URL = "/conta/"
LOGOUT_REDIRECT_URL = "/"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation." + name}
                           for name in ("UserAttributeSimilarityValidator", "MinimumLengthValidator",
                                        "CommonPasswordValidator", "NumericPasswordValidator")]


INSTALLED_APPS.append("portal")
PASSWORD_RESET_TIMEOUT = 3600
EMAIL_BACKEND = ("django.core.mail.backends.console.EmailBackend" if DEBUG
                 else "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = os.getenv("SMTP_HOST", "localhost")
EMAIL_PORT = int(os.getenv("SMTP_PORT", "587"))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv("SMTP_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("SMTP_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DOMI_FROM_EMAIL", "domibrasil@localhost")
EMAIL_TIMEOUT = 10
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
INSTALLED_APPS.append("editorial")
INSTALLED_APPS.append("wiki")
INSTALLED_APPS.append("galeria")
