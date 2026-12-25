import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
# Vercel sets VERCEL=1. Its hostnames, HTTPS and proxy are known, so a connected
# database is all the site needs before the first administrator signs up.
HOSTED = os.getenv("VERCEL") == "1"
MISSING_SETTINGS = []
SECRET_KEY = os.environ.get("SECRET_KEY") or ("" if HOSTED else "test-only")
if not SECRET_KEY:
    import hashlib, hmac, secrets
    # Nobody has to make up or store a key: the private database password gives
    # every instance the same one. Changing that password only signs people out.
    database_password = os.getenv("DB_PASSWORD") or os.getenv("PGPASSWORD", "")
    SECRET_KEY = hmac.new(database_password.encode(), b"workstead.secret-key.v1", hashlib.sha512).hexdigest() if len(database_password) >= 12 else secrets.token_urlsafe(50)
    if (os.getenv("DB_HOST") or os.getenv("PGHOST")) and len(database_password) < 12:
        MISSING_SETTINGS.append("a database password of at least 12 characters")
DEBUG = os.environ.get("DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "*" if DEBUG else "localhost,127.0.0.1").split(",")
VERCEL_HOSTS = [h for h in (os.getenv(n) for n in ("VERCEL_PROJECT_PRODUCTION_URL","VERCEL_BRANCH_URL","VERCEL_URL")) if h] if HOSTED else []
ALLOWED_HOSTS += [h for h in VERCEL_HOSTS if h not in ALLOWED_HOSTS]
ROOT_URLCONF = "app.urls"
INSTALLED_APPS = ["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","workspace"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
# Neon's Vercel integration supplies the PG* names. DB_* wins when both are set.
def database_setting(name, neon):
    return os.getenv("DB_"+name) or os.getenv(neon, "")
if os.getenv("DB_ENGINE") or database_setting("HOST", "PGHOST"):
    DATABASES = {"default":{"ENGINE":os.getenv("DB_ENGINE","django.db.backends.postgresql"),"NAME":database_setting("NAME","PGDATABASE") or "workstead","USER":database_setting("USER","PGUSER"),"PASSWORD":database_setting("PASSWORD","PGPASSWORD"),"HOST":database_setting("HOST","PGHOST"),"PORT":database_setting("PORT","PGPORT")}}
    if HOSTED and DATABASES["default"]["ENGINE"].endswith("postgresql"):
        DATABASES["default"]["OPTIONS"] = {"sslmode":"require"}
        # Pooled connections cannot keep a cursor open between transactions.
        DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
else:
    DATABASES = {"default":{"ENGINE":"django.db.backends.sqlite3","NAME":":memory:" if HOSTED else BASE_DIR/"db.sqlite3"}}
    if HOSTED: MISSING_SETTINGS.append("a PostgreSQL database")
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR/"static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/login/"
USE_TZ = True

STATIC_ROOT = BASE_DIR / "staticfiles"
MIDDLEWARE.insert(1,"whitenoise.middleware.WhiteNoiseMiddleware")
if HOSTED or os.getenv("PRODUCTION") == "1":
    from django.core.exceptions import ImproperlyConfigured
    if DEBUG or len(SECRET_KEY) < 50 or SECRET_KEY.startswith("local-development") or "*" in ALLOWED_HOSTS:
        raise ImproperlyConfigured("Production requires DEBUG off, a strong secret and explicit allowed hosts.")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 3600
    CSRF_TRUSTED_ORIGINS = [x for x in os.getenv("CSRF_TRUSTED_ORIGINS","").split(",") if x] + ["https://"+h for h in VERCEL_HOSTS]
    if HOSTED or os.getenv("TRUST_PROXY") == "1":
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
