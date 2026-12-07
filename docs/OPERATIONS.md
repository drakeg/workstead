# Operations

## Current local environment
Run `docker compose up -d --build` from repository root. Default URL http://localhost:8094. Change PORT to avoid conflicts. Create the initial administrator interactively with `docker compose exec web python manage.py createsuperuser`. Create a Space, Membership and Project in /admin/. Sign in at /login/. Inspect with `docker compose ps` and `docker compose logs web`.

Database data lives in the Compose data volume. Do not run down -v unless deliberately deleting data. DB_NAME, DB_USER, DB_PASSWORD and SECRET_KEY are deployment inputs. Current Compose uses debug mode and Gunicorn; do not expose it to the public internet or use default credentials for production.

## Production readiness gate
Gunicorn, static serving and /health/ are implemented. For production set PRODUCTION=1, DEBUG=0, a strong SECRET_KEY, explicit ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS. Enable TRUST_PROXY=1 only behind a trusted proxy that strips incoming forwarded headers. TLS termination, secret injection, migration procedure, backups and restore drill still require deployment validation. Test external database configuration and document supported engines. Document upgrade and rollback before pilot. These are outstanding tasks, not current capabilities.
