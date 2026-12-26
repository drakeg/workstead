# Sprint roadmap

Deliver complete usable feature sets, not isolated UI changes. Work continuously through ready items; use draft PRs for incomplete work. No sprint is complete until its acceptance criteria and the shared definition of done pass. Estimates are planning targets, not commitments.

## Sprint 1 — Complete project workspace (in progress)
First-run acceptance: fresh installation creates its first administrator and workspace through the browser; subsequent setup attempts are denied.
Goal: a small team can administer its own workspace and manage daily work without Django admin.
- Delivered in PR #1: database authentication, membership roles, project boards, task create/edit/status/priority/due date, basic isolation tests, Compose.
- WS-101 (partial: creation and existing-account delegation implemented): workspace/project CRUD, archive and delegated membership administration.
- WS-102: assignments, labels, stable task identifiers, task detail/history and accessible read-only details.
- WS-103: drag/drop with persisted ordering, keyboard alternative, list view, filters and search.
- WS-104 (partial: redesigned workbench and persistent navigation): command palette, responsive navigation, branding and account settings.
- WS-105 (partial: WSGI, static assets, health and production settings implemented): secure deployment configuration, production server, static assets, health checks and database configuration.
Acceptance: owner creates workspace, delegates admin, invites member/viewer; member creates, assigns, filters and moves tasks; reload preserves ordering; viewer cannot mutate; another workspace cannot read or write any resource; browser workflows pass desktop/mobile and keyboard checks. Deployment documentation and clean install verified.

## Sprint 2 — Knowledge workspace
Goal: usable Confluence-style documentation in the same account and permission model.
- KB-201: knowledge spaces, nested page tree, create/move/archive pages, breadcrumbs.
- KB-202: rich text and Markdown, code blocks, tables, attachments and Mermaid; sanitize content.
- KB-203: immutable revisions, compare/restore, templates, drafts and publishing.
- KB-204: permission-aware search, page/task links, backlinks and related work.
Acceptance: create nested runbook, link a task, search it, edit and restore an earlier revision; unauthorized users cannot retrieve pages, attachments, revisions or search snippets. Verify export and editor keyboard accessibility.

## Sprint 3 — Agile delivery
Goal: teams plan and execute a complete sprint.
- AG-301: epics/modules, subtasks, dependencies, estimates, custom workflows and fields.
- AG-302: backlog prioritization, sprint planning, start/complete sprint and carryover.
- AG-303: saved views, reporting, velocity and burndown from actual task history.
Acceptance: plan backlog, run sprint, close with unfinished work carried over; reports reconcile with persisted events; dependency cycles rejected; all operations tenant scoped.

## Sprint 4 — Collaboration and integration
Goal: teams and authorized automation work together without manual duplication.
- IN-401: comments, mentions, notifications, activity and preferences.
- IN-402: versioned REST API, OpenAPI, scoped tokens, rate limits, audit records.
- IN-403: GitHub/GitLab integration, signed webhooks, retry/idempotency, scoped MCP and CLI.
- IN-404: concurrent editing and conflict handling, with provider-independent transport.
Acceptance: two users collaborate, agent reads/writes only authorized objects, webhook replay does not duplicate work, revoked credentials fail, notifications respect permissions.

## Sprint 5 — Migration, portability and pilot
Goal: customer can migrate, deploy, operate and recover independently.
- OP-501: OpenBoard JSON, Jira and Confluence import with dry run, mapping, error report and idempotency.
- OP-502: export, backup/restore, attachment storage adapters, configurable branding and email.
- OP-503: deployment profiles, supported database matrix, upgrade/rollback, security and accessibility audit.
- OP-504: demo workspace, pilot onboarding, pricing interviews and operational runbook.
Acceptance: migrate representative fixture, reconcile counts/links, restore to clean environment, verify permissions and customer branding, document tested deployment targets. No claim of customer validation until observed.

## Shared definition of done
- Working end-to-end workflow on persistent data; migrations reviewed and tested.
- Unit/integration and browser tests, negative authorization cases, CI green.
- Build, deploy, test, fix, redeploy; verify actual runtime and report evidence.
- Accessibility, responsive layouts, keyboard/focus and anti-AI visual review.
- README, backlog, sprint, release notes, operator/user docs and badges updated.
- Reviewable PR; branch protection respected; no secrets or destructive changes.
- Unmet criteria remain open, not silently deferred or marked complete.

Sprint 1 implementation increment: task assignments scoped to workspace members, labels, task activity, read-only detail, searchable list, drag/drop ordering and installation diagnostics implemented. Remaining acceptance: GUI database bootstrap, invitations, archive/edit management, command palette, keyboard reordering and browser verification. Sprint remains open.

## Ecosystem integration sprint — Paperclip readiness (in progress)
Goal: Workstead can securely exchange scoped project work with independently operated Paperclip and Tickets installations without assuming shared authentication, databases, tenant IDs, or deployed cross-service contracts. Initial increment adds owner-managed scoped tokens and versioned task endpoints with replay-safe external references. Outstanding: rate limiting, paginated API, audited token management, contract conformance, integration smoke tests and optional event delivery. The approved Workbench visual baseline must remain unchanged. Do not claim Paperclip or Tickets integration is active until end-to-end tests with those services pass.

Ecosystem hardening increment: cursor pagination/filtering, credential expiry, rate limiting, payload size checks and optional optimistic update protection. Remaining: signed webhooks/outbox, OpenAPI, project mappings, Paperclip app and live integration tests.

Agent knowledge increment: project documentation UI, search, scoped agent read/write API, immutable revision history and stale-write protection. Remaining: hierarchy, rich editing, restore, project planning API, installable Paperclip adapter and live Tickets integration.

Linked tasks increment: link, unlink and changed-task API calls, and Paperclip task numbers on the board. The Workstead app for Paperclip keeps a linked pair open or closed together. Remaining: signed webhooks, so a hosted Paperclip hears of a change at once.
