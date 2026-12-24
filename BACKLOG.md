# Prioritized backlog

Status: ready = actionable; planned = dependency not complete. IDs map to SPRINTS.md. P0 security/build failures interrupt normal work.

| ID | Priority | Status | Deliverable | Depends on |
|---|---|---|---|---|
| WS-105 | P0 | Ready | Secure runtime, static assets, health and configuration | Foundation |
| WS-101 | P1 | Ready | Workspace/project and delegated member management | Foundation |
| WS-102 | P1 | Ready | Task metadata, assignments, history and detail | WS-101 |
| WS-103 | P1 | Ready | Persistent board ordering, list, filters | WS-102 |
| WS-104 | P1 | Ready | Navigation, branding, command palette | WS-101 |
| KB-201 | P1 | Planned | Knowledge hierarchy | Sprint 1 |
| KB-202 | P1 | Planned | Document editing and attachments | KB-201 |
| KB-203 | P1 | Planned | Revisions and publishing | KB-202 |
| KB-204 | P1 | Planned | Search and cross-links | KB-203 |
| AG-301 | P1 | Planned | Epics, dependencies, custom workflows | Sprint 2 |
| AG-302 | P1 | Planned | Sprint lifecycle | AG-301 |
| AG-303 | P2 | Planned | Delivery reports | AG-302 |
| IN-401 | P1 | Planned | Team collaboration | Sprint 3 |
| IN-402 | P1 | Planned | REST API and scoped credentials | Sprint 3 |
| IN-403 | P1 | Planned | SCM, MCP, CLI and webhooks | IN-402 |
| IN-404 | P2 | Planned | Concurrent document editing | KB-203 |
| OP-501 | P1 | Planned | Migration | Sprint 4 |
| OP-502 | P1 | Planned | Backup/export and branding | Sprint 4 |
| OP-503 | P1 | Planned | Deployment matrix and hardening | OP-502 |
| OP-504 | P1 | Planned | Pilot and commercial validation | OP-503 |

## Known gaps
- Development server, debug mode and default credentials: local testing only.
- Django admin is global staff administration, not delegated workspace administration.
- Board movement uses forms; no drag/drop, ordering, task assignment or knowledge pages yet.
- Browser accessibility and production deployment not verified.
- License decision and dependency license review outstanding.

Triage new defects by customer impact, security and reproducibility. Record acceptance criteria and evidence before closing.

## P0 installation architecture
- Implement protected first-run database selection and connectivity validation, persistent configuration adapter for self-hosted deployments, and secure serverless bootstrap adapter.
- Extend GUI configuration to email, storage, authentication, branding, and backup. General settings persistence implemented; timezone runtime behavior and remaining integrations pending.

## Paperclip ecosystem integration
- EC-101 (implemented in branch): tenant-scoped bearer credentials, owner/admin GUI issuance and revocation; versioned task read/create/update API, replay-safe external references, authorization regression tests.
- EC-102 (P0 before untrusted internet API): per-token rate limiting, request limits, pagination, OpenAPI schema, credential expiry/rotation, audit access and optimistic concurrency.
- EC-103 (P1): signed outbound webhook events, retry/outbox and delivery inspection; optional pull-based connector for Paperclip/Tickets after confirming their inbound endpoints.
- EC-104 (P1): customer-controlled mapping between external organizations and Workstead workspaces/projects; integration health and test-connection GUI.
- EC-105 (P1): production database integration tests, container LAN smoke tests, Vercel preview end-to-end verification, negative access tests and release readiness.

## EC-106 — Paperclip agent workspace app (P1)
Build an installable Paperclip app/connector for Workstead and coordinate the Tickets connector contract. Agents must use Workstead for project plans, sprint/backlog management, documentation, runbooks and progress evidence, and Tickets for help desk incidents, requests and escalations. Paperclip remains the execution and delegation authority. Provide discoverable agent tools, scoped service identities, explicit workspace/project mappings, links between records, audit history, retry-safe operations and GUI connection setup. Include engineering, QA and marketing workflows. Preserve Workstead's approved visual baseline and independent operation. Acceptance: an authorized Paperclip agent creates and updates a plan, publishes documentation, links work to a help desk ticket, and reports progress; unauthorized cross-workspace access is denied. Verify against actual Paperclip and Tickets instances before declaring complete. Coordinate contracts without modifying other repositories without authorization.

EC-106 increment: projects API (list with counts, replay-safe create) and the installable Workstead app in the drakeg/paperclip fork (packages/plugins/plugin-workstead). Tickets linking remains open.

EC-106 increment: project knowledge UI and scoped documentation API implemented in agent-knowledge branch; Paperclip app installation, project planning and ticket workflow remain open.
