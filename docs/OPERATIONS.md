# Operations

## Current local environment
Run `docker compose up -d --build` from repository root. Default URL http://localhost:8094. Change PORT to avoid conflicts. Create the initial administrator interactively with `docker compose exec web python manage.py createsuperuser`. Create a Space, Membership and Project in /admin/. Sign in at /login/. Inspect with `docker compose ps` and `docker compose logs web`.

Database data lives in the Compose data volume. Do not run down -v unless deliberately deleting data. DB_NAME, DB_USER, DB_PASSWORD and SECRET_KEY are deployment inputs. Current Compose uses debug mode and a development server; do not expose it to the public internet or use default credentials for production.

## Production readiness gate
Implement production WSGI server, static collection/serving, secure cookies, trusted hosts/origins, TLS termination, secret injection, health/readiness, migration procedure, backups and restore drill. Test external database configuration and document supported engines. Document upgrade and rollback before pilot. These are outstanding tasks, not current capabilities.
