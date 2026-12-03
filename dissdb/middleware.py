from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.http import JsonResponse


class HealthCheckMiddleware:
    """Answer /health/ before host validation; 503 until the DB is migrated."""

    def __init__(self, get_response):
        self.get_response = get_response
        # Migrations ship with the image, so once applied they stay applied
        # for this process; skip rebuilding the migration graph per probe.
        self.migrated = False

    def __call__(self, request):
        if request.path != "/health/":
            return self.get_response(request)
        try:
            connection.ensure_connection()
            if not self.migrated:
                executor = MigrationExecutor(connection)
                plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
                if plan:
                    return _unhealthy("migrations pending")
                self.migrated = True
        except Exception:
            return _unhealthy("database unavailable")
        return JsonResponse({"status": "ok", "code": 200})


def _unhealthy(detail):
    return JsonResponse({"status": "error", "code": 503, "detail": detail}, status=503)
