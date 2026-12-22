# Workstead

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://python.org) [![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django)](https://djangoproject.com) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue?logo=postgresql)](https://postgresql.org) [![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](https://docs.docker.com/compose/)
[![CI](https://github.com/drakeg/workstead/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/workstead/actions/workflows/ci.yml) [![Issues](https://img.shields.io/github/issues/drakeg/workstead)](https://github.com/drakeg/workstead/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/workstead)](https://github.com/drakeg/workstead/pulls)

Self-hosted project management and knowledge workspace.

Local development: run `docker compose up -d --build`, then open http://localhost:8094/ and complete first-run setup to create your administrator account and initial workspace. Existing installations go directly to login. Set PORT to change the exposed port. Users can create workspaces and owners can delegate administration to existing accounts from the home page. Development credentials and debug mode are not suitable for production. SQLite is available for local tests; PostgreSQL is the Compose default.

## Project documentation
- [Product direction](docs/PRODUCT.md)
- [Sprint roadmap and acceptance criteria](SPRINTS.md)
- [Prioritized backlog](BACKLOG.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Operations](docs/OPERATIONS.md)
- [Security](docs/SECURITY.md)
- [Design contract](DESIGN.md)
- [Contribution guide](CONTRIBUTING.md)
- [Agent instructions](AGENTS.md)
- [Release history](RELEASES.md)

Status: Sprint 1 foundation merged; full project workspace and knowledge management are not yet complete. No production release has been published.

## Paperclip and ecosystem integration

Workstead exposes an optional, versioned task API with workspace-scoped bearer credentials. See [integration contract](docs/ECOSYSTEM_INTEGRATION.md) for setup, isolation, replay protection and limitations. Paperclip, Tickets, Hindsight and GitHub remain independently operated; no integration is enabled by default.
