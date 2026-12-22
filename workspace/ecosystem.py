"""Tenant-scoped, optional machine API for independent ecosystem clients."""
import hashlib
import json
import secrets
from django.db import models, transaction, IntegrityError
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Space, Membership, Project, Task, TaskEvent

class IntegrationToken(models.Model):
    space = models.ForeignKey(Space, on_delete=models.CASCADE, related_name="integration_tokens")
    name = models.CharField(max_length=100)
    token_hash = models.CharField(max_length=64, unique=True)
    scopes = models.CharField(max_length=255, default="tasks:read")
    created_by = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

class ExternalReference(models.Model):
    """No cross-app credentials or implicit shared tenant identifiers."""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="external_references")
    provider = models.CharField(max_length=30)
    external_id = models.CharField(max_length=160)
    external_url = models.URLField(blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["task", "provider", "external_id"], name="unique_task_external_reference")]

def create_integration_token(space, name, scopes, created_by):
    raw = "ws_" + secrets.token_urlsafe(36)
    token = IntegrationToken.objects.create(space=space, name=name, scopes=",".join(sorted(set(scopes))),
                                            created_by=created_by, token_hash=hashlib.sha256(raw.encode()).hexdigest())
    return token, raw

def error(message, status=400):
    return JsonResponse({"error": message}, status=status)

def authenticate(request, scope):
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    raw = header.removeprefix("Bearer ")
    if not raw or len(raw) > 256:
        return None
    digest = hashlib.sha256(raw.encode()).hexdigest()
    token = IntegrationToken.objects.select_related("space").filter(token_hash=digest, revoked_at__isnull=True).first()
    if not token or scope not in token.scopes.split(","):
        return None
    IntegrationToken.objects.filter(pk=token.pk).update(last_used_at=timezone.now())
    return token

def serialize_task(task):
    return {"id": str(task.pk), "project_id": str(task.project_id), "title": task.title,
            "description": task.description, "status": task.status, "priority": task.priority,
            "assignee_id": str(task.assignee_id) if task.assignee_id else None,
            "updated_at": task.updated.isoformat(),
            "references": [{"provider": r.provider, "external_id": r.external_id, "url": r.external_url} for r in task.external_references.all()]}

@csrf_exempt
@require_http_methods(["GET", "POST"])
def tasks_api(request):
    required = "tasks:write" if request.method == "POST" else "tasks:read"
    token = authenticate(request, required)
    if not token:
        return error("Unauthorized", 401)
    if request.method == "GET":
        tasks = Task.objects.filter(project__space=token.space).select_related("project").prefetch_related("external_references").order_by("pk")[:100]
        return JsonResponse({"version": "1", "items": [serialize_task(t) for t in tasks]})
    try:
        body = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error("Invalid JSON")
    if not isinstance(body, dict) or set(body) - {"project_id", "title", "description", "status", "priority", "reference"}:
        return error("Unsupported fields")
    try:
        project = Project.objects.get(pk=body.get("project_id"), space=token.space)
    except (Project.DoesNotExist, ValueError, TypeError):
        return error("Project not found", 404)
    title = body.get("title")
    if not isinstance(title, str) or not title.strip() or len(title) > 200:
        return error("Invalid title")
    status, priority = body.get("status", "backlog"), body.get("priority", "normal")
    description = body.get("description", "")
    if status not in dict(Task.STATES) or priority not in ("low", "normal", "high") or not isinstance(description, str) or len(description) > 100000:
        return error("Invalid task fields")
    ref = body.get("reference")
    if ref is not None and (not isinstance(ref, dict) or set(ref) != {"provider", "external_id", "url"} or
                            ref.get("provider") not in ("paperclip", "tickets", "github") or
                            not isinstance(ref.get("external_id"), str) or not 0 < len(ref["external_id"]) <= 160 or
                            not isinstance(ref.get("url"), str) or len(ref["url"]) > 200 or (ref["url"] and not ref["url"].startswith("https://"))):
        return error("Invalid reference")
    with transaction.atomic():
        if ref:
            project = Project.objects.select_for_update().get(pk=project.pk)
            existing = Task.objects.filter(project=project, external_references__provider=ref["provider"],
                                           external_references__external_id=ref["external_id"]).first()
            if existing:
                return JsonResponse({"version": "1", "item": serialize_task(existing), "replayed": True})
        task = Task.objects.create(project=project, title=title.strip(), description=description, status=status, priority=priority)
        if ref:
            ExternalReference.objects.create(task=task, provider=ref["provider"], external_id=ref["external_id"], external_url=ref["url"])
        TaskEvent.objects.create(task=task, action=f"Created via {token.name}")
    return JsonResponse({"version": "1", "item": serialize_task(task)}, status=201)

@csrf_exempt
@require_http_methods(["GET", "PATCH"])
def task_api(request, task_id):
    token = authenticate(request, "tasks:write" if request.method == "PATCH" else "tasks:read")
    if not token:
        return error("Unauthorized", 401)
    task = Task.objects.filter(pk=task_id, project__space=token.space).prefetch_related("external_references").first()
    if not task:
        return error("Task not found", 404)
    if request.method == "GET":
        return JsonResponse({"version": "1", "item": serialize_task(task)})
    try:
        body=json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error("Invalid JSON")
    if not isinstance(body, dict) or not body or set(body) - {"status", "title", "description", "priority"}:
        return error("Unsupported fields")
    if "status" in body and body["status"] not in dict(Task.STATES):
        return error("Invalid status")
    if "priority" in body and body["priority"] not in ("low", "normal", "high"):
        return error("Invalid priority")
    if "title" in body and (not isinstance(body["title"], str) or not 0 < len(body["title"].strip()) <= 200):
        return error("Invalid title")
    if "description" in body and (not isinstance(body["description"], str) or len(body["description"]) > 100000):
        return error("Invalid description")
    for k, v in body.items():
        setattr(task,k,v.strip() if k=="title" else v)
    task.save(update_fields=[*body.keys(), "updated"])
    TaskEvent.objects.create(task=task, action=f"Updated via {token.name}")
    return JsonResponse({"version": "1", "item": serialize_task(task)})
