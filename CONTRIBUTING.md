# Contributing

1. Choose a ready backlog item and read its sprint acceptance criteria.
2. Create a branch from current main; preserve existing work.
3. Start the local environment using README instructions.
4. Add migrations and tests for new behavior, including authorization failures.
5. Run `python manage.py makemigrations --check --dry-run` and `python manage.py test` in the configured environment; verify actual browser workflows for UI changes.
6. Update documentation, backlog status and release notes; inspect badges against actual dependencies and workflows.
7. Open a PR describing changes, test evidence, migration risks, screenshots for UI changes, and remaining gaps. Draft incomplete work.
8. Resolve CI failures and review findings before merge. Never bypass required review.
