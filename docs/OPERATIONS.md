# Operations

## Current local environment
Run `docker compose up -d --build` from repository root. Default URL http://localhost:8094. Change PORT to avoid conflicts. Open the application in a trusted private network before exposing it to other users. The first-run form creates the initial administrator and workspace, then permanently closes. Existing accounts are preserved. CLI createsuperuser remains an operator recovery option. Inspect with `docker compose ps` and `docker compose logs web`.

Database data lives in the Compose data volume. Do not run down -v unless deliberately deleting data. DB_NAME, DB_USER, DB_PASSWORD and SECRET_KEY are deployment inputs. Current Compose uses debug mode and Gunicorn; do not expose it to the public internet or use default credentials for production.

## Production readiness gate
Gunicorn, static serving and /health/ are implemented. For production set PRODUCTION=1, DEBUG=0, a strong SECRET_KEY, explicit ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS. Enable TRUST_PROXY=1 only behind a trusted proxy that strips incoming forwarded headers. TLS termination, secret injection, migration procedure, backups and restore drill still require deployment validation. Test external database configuration and document supported engines. Document upgrade and rollback before pilot. These are outstanding tasks, not current capabilities.

## Vercel deployment
1. In the Vercel project, open Storage and connect a Neon Postgres database to **Production**. Its settings are picked up by themselves. Any other PostgreSQL works with DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD (at least 12 characters).
2. Redeploy. The production build applies database migrations before the new version goes live; preview builds never touch the database.
3. Open the site and create the administrator. Do this straight away: the page belongs to whoever uses it first, and closes after the first account.

There is no setup code and no key to make up. The signing key comes from the private database password unless SECRET_KEY is set.

Hostnames, HTTPS, secure cookies and proxy headers are set automatically on Vercel. Add ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS only for a custom domain. Until a database is connected, every page leads to /installation/, which names what is missing. A failed migration fails the build and leaves the current version running. Back up the database before a release with a destructive migration.

General application settings are available at /settings/ to system administrators. Database bootstrap remains deployment-configured until the protected installer and durable configuration adapters are implemented. Do not expose an unclaimed installer publicly.

The /installation/ diagnostic page works without database-backed authentication or templates. It distinguishes unavailable database and pending migrations without exposing connection credentials. It is read-only: database selection and secure persistence remain outstanding.

Integration credentials are managed by a workspace owner/admin at `/spaces/<id>/integrations/`. Bearer tokens are shown only once, stored as SHA-256 hashes, bound to one workspace, and may be revoked immediately. Integration is disabled by default until a token is explicitly created. Require HTTPS for remote integrations; avoid connecting a publicly accessible preview to production agent workloads.
