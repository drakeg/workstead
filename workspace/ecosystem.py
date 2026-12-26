"""Tenant-scoped, optional machine API for independent ecosystem clients."""
import hashlib
import json
import secrets
from datetime import timedelta
from django.db import models, transaction, IntegrityError
from django.db.models import Q, F
from django.http import JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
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
    expires_at = models.DateTimeField(null=True, blank=True)
    # Connected apps stay connected while they are in use.
    renews = models.BooleanField(default=False)
    window_started = models.DateTimeField(null=True, blank=True)
    window_count = models.PositiveIntegerField(default=0)

class ExternalReference(models.Model):
    """No cross-app credentials or implicit shared tenant identifiers."""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="external_references")
    provider = models.CharField(max_length=30)
    external_id = models.CharField(max_length=160)
    external_url = models.URLField(blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["task", "provider", "external_id"], name="unique_task_external_reference")]

TOKEN_LIFETIME = timedelta(days=90)

def create_integration_token(space, name, scopes, created_by, renews=False):
    raw = "ws_" + secrets.token_urlsafe(36)
    token = IntegrationToken.objects.create(space=space, name=name, scopes=",".join(sorted(set(scopes))),
                                            created_by=created_by, renews=renews, expires_at=timezone.now()+TOKEN_LIFETIME, token_hash=hashlib.sha256(raw.encode()).hexdigest())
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
    now=timezone.now()
    with transaction.atomic():
        token=IntegrationToken.objects.select_for_update().get(pk=token.pk)
        if token.revoked_at or (token.expires_at and token.expires_at <= now):
            return None
        if not token.window_started or token.window_started <= now-timedelta(minutes=1):
            token.window_started=now
            token.window_count=0
        if token.window_count >= 120:
            return error("Rate limit exceeded",429)
        token.window_count+=1
        token.last_used_at=now
        if token.renews and token.expires_at:
            token.expires_at=now+TOKEN_LIFETIME
        token.save(update_fields=["window_started","window_count","last_used_at","expires_at"])
    return token

PROVIDERS = ("paperclip", "tickets", "github")

def valid_reference(ref):
    external_id, url = ref.get("external_id"), ref.get("url")
    return (isinstance(external_id, str) and 0 < len(external_id) <= 160 and
            isinstance(url, str) and len(url) <= 200 and (not url or url.startswith("https://")))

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
    if isinstance(token,JsonResponse):
        token["Retry-After"]="60"
        return token
    if not token:
        return error("Unauthorized", 401)
    if request.method == "GET":
        try:
            limit=int(request.GET.get("limit",100))
            after=int(request.GET.get("after",0))
            if not 1 <= limit <= 100 or after < 0: raise ValueError()
        except ValueError:
            return error("Invalid pagination")
        tasks=Task.objects.filter(project__space=token.space,pk__gt=after)
        if "status" in request.GET:
            status=request.GET["status"]
            if status not in dict(Task.STATES): return error("Invalid status")
            tasks=tasks.filter(status=status)
        if "project_id" in request.GET:
            try: tasks=tasks.filter(project_id=int(request.GET["project_id"]))
            except ValueError: return error("Invalid project")
        if "provider" in request.GET:
            linked=ExternalReference.objects.filter(provider=request.GET["provider"])
            if "external_id" in request.GET: linked=linked.filter(external_id=request.GET["external_id"])
            tasks=tasks.filter(pk__in=linked.values("task_id"))
        if "updated_since" in request.GET:
            try: since=parse_datetime(request.GET["updated_since"])
            except ValueError: since=None
            if not since or timezone.is_naive(since): return error("Invalid updated_since")
            tasks=tasks.filter(updated__gte=since)
        items=list(tasks.prefetch_related("external_references").order_by("pk")[:limit+1])
        return JsonResponse({"version":"1","items":[serialize_task(t) for t in items[:limit]],"next_after":str(items[limit-1].pk) if len(items)>limit else None})
    if len(request.body)>262144: return error("Request too large",413)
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
    if not isinstance(status,str) or status not in dict(Task.STATES) or priority not in ("low", "normal", "high") or not isinstance(description, str) or len(description) > 100000:
        return error("Invalid task fields")
    ref = body.get("reference")
    if ref is not None and (not isinstance(ref, dict) or set(ref) != {"provider", "external_id", "url"} or
                            ref.get("provider") not in PROVIDERS or not valid_reference(ref)):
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
    if isinstance(token,JsonResponse):
        token["Retry-After"]="60"
        return token
    if not token:
        return error("Unauthorized", 401)
    task = Task.objects.filter(pk=task_id, project__space=token.space).prefetch_related("external_references").first()
    if not task:
        return error("Task not found", 404)
    if request.method == "GET":
        return JsonResponse({"version": "1", "item": serialize_task(task)})
    if len(request.body)>262144: return error("Request too large",413)
    try:
        body=json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error("Invalid JSON")
    if not isinstance(body, dict) or not body or set(body) - {"status", "title", "description", "priority"}:
        return error("Unsupported fields")
    if "status" in body and (not isinstance(body["status"],str) or body["status"] not in dict(Task.STATES)):
        return error("Invalid status")
    if "priority" in body and body["priority"] not in ("low", "normal", "high"):
        return error("Invalid priority")
    if "title" in body and (not isinstance(body["title"], str) or not 0 < len(body["title"].strip()) <= 200):
        return error("Invalid title")
    if "description" in body and (not isinstance(body["description"], str) or len(body["description"]) > 100000):
        return error("Invalid description")
    with transaction.atomic():
        task=Task.objects.select_for_update().get(pk=task.pk)
        expected=request.headers.get("If-Unmodified-Since-Version")
        if expected and expected != task.updated.isoformat():
            return error("Task changed; reload before updating",409)
        for k,v in body.items():
            setattr(task,k,v.strip() if k=="title" else v)
        task.save(update_fields=[*body.keys(),"updated"])
        TaskEvent.objects.create(task=task,action=f"Updated via {token.name}")
    return JsonResponse({"version": "1", "item": serialize_task(task)})

@csrf_exempt
@require_http_methods(["PUT", "DELETE"])
def task_reference_api(request, task_id, provider):
    """Link a task to one record in another service, or remove that link."""
    token = authenticate(request, "tasks:write")
    if isinstance(token, JsonResponse):
        token["Retry-After"] = "60"
        return token
    if not token:
        return error("Unauthorized", 401)
    if provider not in PROVIDERS:
        return error("Unknown provider", 404)
    ref = None
    if request.method == "PUT":
        if len(request.body) > 4096: return error("Request too large", 413)
        try:
            ref = json.loads(request.body)
        except (ValueError, UnicodeDecodeError):
            return error("Invalid JSON")
        if not isinstance(ref, dict) or set(ref) != {"external_id", "url"} or not valid_reference(ref):
            return error("Invalid reference")
    with transaction.atomic():
        # Lock the workspace so two requests can't link the same record twice.
        Space.objects.select_for_update().get(pk=token.space.pk)
        task = Task.objects.select_for_update().filter(pk=task_id, project__space=token.space).first()
        if not task:
            return error("Task not found", 404)
        links = ExternalReference.objects.filter(provider=provider)
        if ref and links.filter(task__project__space=token.space, external_id=ref["external_id"]).exclude(task=task).exists():
            return error("Already linked to another task", 409)
        links.filter(task=task).delete()
        if ref:
            ExternalReference.objects.create(task=task, provider=provider, external_id=ref["external_id"], external_url=ref["url"])
        task.save(update_fields=["updated"])
        TaskEvent.objects.create(task=task, action=(f"Linked to {ref['external_id']} via {token.name}" if ref else f"Unlinked from {provider} via {token.name}")[:200])
    return JsonResponse({"version": "1", "item": serialize_task(task)})

def serialize_project(project):
    return {"id": str(project.pk), "name": project.name, "pages": project.page_count,
            "tasks": {state: getattr(project, "count_"+state) for state, _ in Task.STATES}}

def counted_projects(space):
    counts = {"count_"+state: models.Count("task", filter=Q(task__status=state), distinct=True) for state, _ in Task.STATES}
    return Project.objects.filter(space=space).annotate(page_count=models.Count("pages", distinct=True), **counts)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def projects_api(request):
    token = authenticate(request, "projects:write" if request.method == "POST" else "tasks:read")
    if isinstance(token, JsonResponse):
        token["Retry-After"] = "60"
        return token
    if not token:
        return error("Unauthorized", 401)
    if request.method == "GET":
        try:
            after = int(request.GET.get("after", 0))
            if after < 0: raise ValueError()
        except ValueError:
            return error("Invalid cursor")
        rows = list(counted_projects(token.space).filter(pk__gt=after).order_by("pk")[:101])
        return JsonResponse({"version": "1", "space": {"id": str(token.space.pk), "name": token.space.name},
                             "items": [serialize_project(p) for p in rows[:100]], "next_after": str(rows[99].pk) if len(rows) > 100 else None})
    if len(request.body) > 262144: return error("Request too large", 413)
    try:
        body = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error("Invalid JSON")
    if not isinstance(body, dict) or set(body) != {"name"}:
        return error("Unsupported fields")
    name = body["name"]
    if not isinstance(name, str) or not 0 < len(name.strip()) <= 120:
        return error("Invalid name")
    with transaction.atomic():
        # Lock the workspace so a retried request returns the project it already made.
        Space.objects.select_for_update().get(pk=token.space.pk)
        existing = Project.objects.filter(space=token.space, name=name.strip()).order_by("pk").first()
        project = existing or Project.objects.create(space=token.space, name=name.strip())
    item = serialize_project(counted_projects(token.space).get(pk=project.pk))
    return JsonResponse({"version": "1", "item": item, "replayed": bool(existing)}, status=200 if existing else 201)
