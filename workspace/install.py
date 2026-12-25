"""Read-only installation diagnostics; never expose database credentials."""
from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.db.utils import DatabaseError
from django.shortcuts import render
from django.views.decorators.http import require_safe

def installation_status():
    if settings.MISSING_SETTINGS:
        return "configuration_required"
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        executor = MigrationExecutor(connection)
        if executor.migration_plan(executor.loader.graph.leaf_nodes()):
            return "migration_required"
        return "ready"
    except (DatabaseError, OSError):
        return "database_unavailable"

@require_safe
def installation_diagnostics(request):
    status = installation_status()
    return render(request, "installation_diagnostics.html", {"installation_status":status,"missing_settings":settings.MISSING_SETTINGS}, status=200 if status=="ready" else 503)
