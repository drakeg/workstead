import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ.get("SECRET_KEY", "test-only")
DEBUG = os.environ.get("DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "*" if DEBUG else "localhost,127.0.0.1").split(",")
ROOT_URLCONF = "app.urls"
INSTALLED_APPS = ["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","workspace"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default":{"ENGINE":os.getenv("DB_ENGINE","django.db.backends.postgresql"),"NAME":os.getenv("DB_NAME","workstead"),"USER":os.getenv("DB_USER",""),"PASSWORD":os.getenv("DB_PASSWORD",""),"HOST":os.getenv("DB_HOST",""),"PORT":os.getenv("DB_PORT","")}} if os.getenv("DB_HOST") or os.getenv("DB_ENGINE") else {"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"db.sqlite3"}}
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR/"static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/login/"
USE_TZ = True

STATIC_ROOT = BASE_DIR / "staticfiles"
MIDDLEWARE.insert(1,"whitenoise.middleware.WhiteNoiseMiddleware")
if os.getenv("PRODUCTION") == "1":
    from django.core.exceptions import ImproperlyConfigured
    if DEBUG or len(SECRET_KEY) < 50 or SECRET_KEY.startswith("local-development") or "*" in ALLOWED_HOSTS:
        raise ImproperlyConfigured("Production requires DEBUG off, a strong secret and explicit allowed hosts.")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 3600
    CSRF_TRUSTED_ORIGINS = [x for x in os.getenv("CSRF_TRUSTED_ORIGINS","").split(",") if x]
    if os.getenv("TRUST_PROXY") == "1":
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO","https")

MIDDLEWARE.append("workspace.middleware.FirstRunMiddleware")
AUTH_PASSWORD_VALIDATORS = [
    {"NAME":"django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator","OPTIONS":{"min_length":12}},
    {"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME":"django.contrib.auth.password_validation.NumericPasswordValidator"},
]
TEMPLATES[0]["OPTIONS"]["context_processors"].append("workspace.context.navigation")
WSGI_APPLICATION = "app.wsgi.application"
TEMPLATES[0]["OPTIONS"]["context_processors"].append("workspace.configuration.site_configuration")
