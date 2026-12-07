# Architecture

Current: Django 5.2 server-rendered templates and CSS, Python 3.12 container, PostgreSQL 17 Compose default, SQLite fallback for local tests. Django sessions and CSRF middleware. Models: Space → Project → Task; Membership joins user to Space with owner/admin/member/viewer role. Current views scope projects by membership and writes by role. Global staff admin is separate from tenant administration.

Target: modular Django application with explicit authorization services, project and knowledge modules, versioned API, integration workers and storage adapters. Introduce client-side components where workflows require them; React is an option, not an implemented dependency. Keep deployment independent of hosting vendors.

Data boundaries: every page, task, attachment, search result, revision, audit event and API token must resolve to a workspace before access. Deny by default. Tenant admins cannot grant global staff privileges. Validate foreign keys against the same workspace. Use transactions for ordering and revisions. Store secrets outside business settings. Sanitize rendered Markdown and rich text.

Portability: PostgreSQL is the primary runtime target; SQLite local tests only until compatibility is verified. Additional Django database backends require explicit migration and integration tests. Support local and S3-compatible attachments in later sprints. Container, VM, ECS and Kubernetes profiles are targets, not verified deployments.
