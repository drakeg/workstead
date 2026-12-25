# Engineering instructions

Workstead is a standalone, portable SMB project and knowledge workspace.
Read SPRINTS.md, BACKLOG.md, DESIGN.md and docs/ARCHITECTURE.md before changing code.
Build → deploy → test → fix → redeploy → continue. Deliver cohesive feature sets; do not stop at a routine PR or sprint boundary when more authorized work is ready.
Use branches and reviewable PRs; respect branch protections. Fix broken CI first. Never claim unverified tests or deployments.
Enforce authorization server-side on every object and mutation; scope queries, search, files and integration tokens to workspace. Add negative tests for cross-tenant access and role escalation.
Use database-backed accounts, delegated administration and runtime settings for non-secret business configuration. Bootstrap credentials and secrets belong in deployment secret stores. No required paid service. Preserve existing data and support configurable deployment/storage/database choices; advertise only tested targets.
Apply Creative Studio and Avoid AI Design skills when available; use DESIGN.md as the interface contract. No Mad Mallard header branding. Test real workflows, mobile, keyboard, focus and accessibility.
Maintain README, SPRINTS, BACKLOG, CONTRIBUTING, RELEASES and relevant docs in every feature PR. Verify actual manifests before adding badges; use dynamic CI/release/license/issues/PR badges and never hardcode passing status. Keep badges compact and avoid duplicates.
Use semantic versioning once releases begin; document migrations and breaking changes. Do not invent customer feedback or validation.

Every fresh installation must provide browser-based first administrator setup, protected by a persistent atomic one-time guard. Never ship default administrator credentials. Existing accounts must not be modified by bootstrap. Setup goes straight to creating the administrator: never add setup codes, setup tokens or keys the owner has to make up, find or remember.

Configuration standard: ordinary application settings must be database-backed and editable through an authorized GUI. First-run installation must detect missing configuration, validate and persist it, and bootstrap the administrator. Infrastructure bootstrap inputs are exceptional and must be documented; never store credentials in ephemeral serverless files. Database changes require a verified migration and recovery path.

## Visual change control
Preserve the approved Workbench appearance documented in DESIGN.md. Feature development is authorized; redesigns are not. Reuse existing templates and CSS patterns and review visual regressions before merging.

## Ecosystem boundaries
Workstead owns its own workspace data, credentials and project/task API. Follow docs/ECOSYSTEM_INTEGRATION.md. Do not change Paperclip or Tickets repositories as part of Workstead development, share databases, or silently synchronize data. Preserve the approved Workbench visual baseline.
