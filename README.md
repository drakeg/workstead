# Workstead

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://python.org) [![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django)](https://djangoproject.com) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue?logo=postgresql)](https://postgresql.org) [![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](https://docs.docker.com/compose/)
[![CI](https://github.com/drakeg/workstead/actions/workflows/ci.yml/badge.svg)](https://github.com/drakeg/workstead/actions/workflows/ci.yml) [![Issues](https://img.shields.io/github/issues/drakeg/workstead)](https://github.com/drakeg/workstead/issues) [![PRs](https://img.shields.io/github/issues-pr/drakeg/workstead)](https://github.com/drakeg/workstead/pulls)

Self-hosted project management and knowledge workspace.

Local development: run `docker compose up -d --build`, then `docker compose exec web python manage.py createsuperuser`. Open http://localhost:8094/admin/ to create spaces, memberships and projects. Sign in at /login/. Set PORT to change the exposed port. Development credentials and debug mode are not suitable for production. SQLite is available for local tests; PostgreSQL is the Compose default.
