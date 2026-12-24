"""Browser-owned integration credentials; secrets displayed only on creation."""
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Membership, Space
from .ecosystem import IntegrationToken, create_integration_token

SCOPES = ('projects:write', 'tasks:read', 'tasks:write', 'knowledge:read', 'knowledge:write')

@login_required
def credentials(request, space_id):
    membership = get_object_or_404(Membership, user=request.user, space_id=space_id)
    if membership.role not in ('owner','admin'):
        return HttpResponseForbidden()
    raw = None
    if request.method == 'POST':
        name = request.POST.get('name','').strip()
        scopes = request.POST.getlist('scopes')
        if name and len(name) <= 100 and scopes and set(scopes).issubset(SCOPES):
            _, raw = create_integration_token(membership.space, name, scopes, request.user)
        else:
            return render(request, 'integrations.html', {'space': membership.space,
                'credentials': IntegrationToken.objects.filter(space=membership.space).order_by('-pk'),
                'error': 'Provide a name and select approved scopes.'}, status=400)
    return render(request, 'integrations.html', {'space': membership.space,
        'credentials': IntegrationToken.objects.filter(space=membership.space).order_by('-pk'),
        'new_secret': raw})

@login_required
@require_POST
def revoke(request, space_id, token_id):
    from django.utils import timezone
    membership = get_object_or_404(Membership, user=request.user, space_id=space_id)
    if membership.role not in ('owner','admin'):
        return HttpResponseForbidden()
    IntegrationToken.objects.filter(pk=token_id, space=membership.space, revoked_at__isnull=True).update(revoked_at=timezone.now())
    return redirect('integration_credentials', space_id=space_id)
