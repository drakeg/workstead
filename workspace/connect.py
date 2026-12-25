"""One-click connections: an owner approves an app here and never handles a token.

This is an OAuth-style authorization code flow with PKCE. The code is short
lived, works once, and is useless without the verifier only the app holds.
"""
import base64
import hashlib
import json
import re
import secrets
from datetime import timedelta
from urllib.parse import urlencode, urlsplit

from django.contrib.auth.decorators import login_required
from django.db import models, transaction
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .ecosystem import IntegrationToken, authenticate, create_integration_token, error
from .models import Membership, Space

CODE_LIFETIME = timedelta(minutes=5)
SCOPES = ("tasks:read", "tasks:write", "projects:write", "knowledge:read", "knowledge:write")

class ConnectCode(models.Model):
    space = models.ForeignKey(Space, on_delete=models.CASCADE)
    user = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    app_name = models.CharField(max_length=60)
    code_hash = models.CharField(max_length=64, unique=True)
    challenge = models.CharField(max_length=43)
    return_to = models.CharField(max_length=500)
    expires_at = models.DateTimeField()

class ReturnRedirect(HttpResponseRedirect):
    allowed_schemes = ["http", "https"]

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def return_address(value):
    """HTTPS anywhere, or plain HTTP on the person's own computer."""
    try:
        url = urlsplit(value)
        local = url.hostname in ("localhost", "127.0.0.1", "::1")
        url.port
    except ValueError:
        return None
    if len(value) > 500 or not url.hostname or url.username or url.password or url.query or url.fragment or re.search(r"[\s\\]", value):
        return None
    return url if url.scheme == "https" or (url.scheme == "http" and local) else None

@login_required
@require_http_methods(["GET", "POST"])
def approve(request):
    values = request.POST if request.method == "POST" else request.GET
    app, return_to, state, challenge = (values.get(k, "") for k in ("app", "return_to", "state", "challenge"))
    address = return_address(return_to)
    if not address or not re.fullmatch(r"[\w .-]{1,60}", app) or not re.fullmatch(r"[\w-]{20,200}", state) or not re.fullmatch(r"[\w-]{43}", challenge):
        return render(request, "connect.html", {"problem": "This connection link is not valid. Go back to the app and press Connect again."}, status=400)
    spaces = [m.space for m in Membership.objects.select_related("space").filter(user=request.user, role__in=("owner", "admin")).order_by("space__name")]
    if not spaces:
        return render(request, "connect.html", {"problem": "Only a workspace owner or admin can connect an app. Ask one of them to do this."}, status=403)
    if request.method == "POST":
        if request.POST.get("decision") != "allow":
            return ReturnRedirect(return_to + "?" + urlencode({"connect": "cancelled", "state": state}))
        space = next((s for s in spaces if str(s.pk) == request.POST.get("space")), None)
        if space:
            now = timezone.now()
            ConnectCode.objects.filter(expires_at__lte=now).delete()
            code = secrets.token_urlsafe(32)
            ConnectCode.objects.create(space=space, user=request.user, app_name=app, code_hash=digest(code), challenge=challenge, return_to=return_to, expires_at=now + CODE_LIFETIME)
            return ReturnRedirect(return_to + "?" + urlencode({"connect": "approved", "code": code, "state": state}))
    return render(request, "connect.html", {"app": app, "return_to": return_to, "state": state, "challenge": challenge, "address": address.netloc, "spaces": spaces})

@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def token_api(request):
    if request.method == "DELETE":
        token = authenticate(request, "tasks:read")
        if isinstance(token, JsonResponse):
            token["Retry-After"] = "60"
            return token
        if not token:
            return error("Unauthorized", 401)
        IntegrationToken.objects.filter(pk=token.pk).update(revoked_at=timezone.now())
        return JsonResponse({"version": "1", "disconnected": True})
    if len(request.body) > 4096:
        return error("Request too large", 413)
    try:
        body = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error("Invalid JSON")
    if not isinstance(body, dict) or set(body) != {"code", "verifier", "return_to"} or not all(isinstance(v, str) and 0 < len(v) <= 500 for v in body.values()):
        return error("Invalid request")
    with transaction.atomic():
        grant = ConnectCode.objects.select_for_update().select_related("space", "user").filter(code_hash=digest(body["code"])).first()
        if grant:
            grant.delete()
    refused = error("This approval has expired or was already used. Connect again.")
    if not grant or grant.expires_at <= timezone.now() or grant.return_to != body["return_to"]:
        return refused
    challenge = base64.urlsafe_b64encode(hashlib.sha256(body["verifier"].encode()).digest()).rstrip(b"=").decode()
    if not constant_time_compare(challenge, grant.challenge) or not Membership.objects.filter(space=grant.space, user=grant.user, role__in=("owner", "admin")).exists():
        return refused
    token, raw = create_integration_token(grant.space, grant.app_name, SCOPES, grant.user, renews=True)
    response = JsonResponse({"version": "1", "token": raw, "space": {"id": str(grant.space.pk), "name": grant.space.name}}, status=201)
    response["Cache-Control"] = "no-store"
    return response
