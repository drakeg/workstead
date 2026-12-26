# Releases

## Unreleased
- Redesigned signed-in workbench with persistent scoped navigation, workspace project/team panels and live overview metrics.
- Browser-based first-run administrator and workspace setup, with persistent one-time initialization guard.
- Workspace creation, project creation and scoped membership addition/removal.
- Gunicorn, WhiteNoise, database health endpoint and opt-in production security settings.
- PR #1 merged: initial Django workspace, membership roles, project board, task editing and movement, Compose and initial tests.
- PR #2 merged: Renovate configuration.
- Sprint 1 remains in progress; no production-ready release or tagged version is asserted.

## Release policy
Use semantic versioning; initial pilot target 0.1.0 after Sprint 1 and Sprint 2 acceptance and security gates. Document features, fixes, migrations, compatibility, known issues and rollback. Publish only after verified CI and deployment checks. Preserve data on upgrade; test restoration before destructive migrations.

### Deployment fixes
- Declare Django WSGI entrypoint and Python runtime for Vercel; document external database and migration requirements.

Unreleased: task metadata, activity history, searchable list, persistent drag/drop ordering, viewer task detail and database recovery diagnostics.

Unreleased: opt-in Workstead ecosystem task API v1, scoped hashed integration credentials with browser creation/revocation, idempotent external task references and contract documentation. No cross-service connection enabled automatically.

Unreleased: integration API pagination/filtering, per-token rate limiting, new credential expiry and optimistic task update checks.

Unreleased: project knowledge pages and versioned agent documentation API with human/agent revision history.

Unreleased: projects API v1 (list with task and page counts, replay-safe create) with a separate projects:write permission, used by the Workstead app for Paperclip.

Unreleased: Compose uses PostgreSQL 17 again. The automated move to 19 could not start: its image needs a different data folder and cannot open existing version 17 data.

Unreleased: Vercel hosting needs only a connected Neon database. Production builds apply migrations, and the first visit goes straight to creating the administrator.

Unreleased: apps connect with one click at /connect/ instead of a copied token, and stay connected while in use.

Unreleased: cleaner layout on every page, with tabs for documentation and connected apps, a compact board and a phone menu.

Unreleased: tasks can be linked to a Paperclip task and show its number. New API calls link, unlink and list changed linked tasks, so the Workstead app for Paperclip can close both together.
