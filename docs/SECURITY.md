# Security

Current controls: Django authentication, CSRF middleware, project membership scoping and role checks on task writes. Initial tests cover cross-workspace read denial and viewer write denial. These are not a comprehensive security audit.

Threat model: cross-tenant ID guessing, privilege escalation, CSRF, stored XSS, malicious attachments, leaked credentials, webhook forgery, search leakage and backup exposure. Test each relevant boundary as features ship. Never trust client-side permission checks. Keep secrets out of Git and logs. Restrict global administration to operators; tenant administrators receive scoped capabilities only.

Report vulnerabilities privately to the repository owner rather than publishing exploit details. Production security gate: dependency review, secure deployment settings, rate limits, audit logs, attachment validation, restore verification and negative authorization tests.
