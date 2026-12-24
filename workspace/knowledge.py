"""Shared human and agent documentation workflow."""
import json
from django import forms
from django.db import transaction
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import KnowledgePage, KnowledgeRevision, Project
from .views import projects, writable
from .ecosystem import authenticate, error

class PageForm(forms.ModelForm):
    class Meta:
        model=KnowledgePage
        fields=["title","body"]
    def clean_body(self):
        body=self.cleaned_data["body"]
        if len(body)>100000: raise forms.ValidationError("Document exceeds 100,000 characters.")
        return body

def record(page,author):
    KnowledgeRevision.objects.create(page=page,version=page.version,title=page.title,body=page.body,author=author)

@login_required
def index(request,pk):
    project=get_object_or_404(projects(request.user),pk=pk)
    pages=project.pages.order_by("title","pk")
    q=request.GET.get("q","").strip()
    if q:
        from django.db.models import Q
        pages=pages.filter(Q(title__icontains=q)|Q(body__icontains=q))
    return render(request,"knowledge_list.html",{"project":project,"pages":pages,"write":writable(request.user,project),"query":q})

@login_required
@require_http_methods(["GET","POST"])
def edit(request,pk,page_id=None):
    project=get_object_or_404(projects(request.user),pk=pk)
    page=get_object_or_404(project.pages,pk=page_id) if page_id else KnowledgePage(project=project)
    write=writable(request.user,project)
    if not write and (not page_id or request.method=="POST"): return HttpResponseForbidden()
    form=PageForm(request.POST or None,instance=page)
    if request.method=="POST" and form.is_valid():
        with transaction.atomic():
            if page_id:
                current=project.pages.select_for_update().get(pk=page_id)
                if request.POST.get("version")!=str(current.version):
                    return render(request,"knowledge_edit.html",{"project":project,"page":page,"form":form,"write":write,"conflict":True},status=409)
                page.version=current.version+1
            page=form.save()
            record(page,request.user.username)
        return redirect("knowledge_edit",pk=pk,page_id=page.pk)
    return render(request,"knowledge_edit.html",{"project":project,"page":page,"form":form,"write":write})

def serialize(page):
    return {"id":str(page.pk),"project_id":str(page.project_id),"title":page.title,"body":page.body,"version":page.version,"updated_at":page.updated.isoformat()}

@csrf_exempt
@require_http_methods(["GET","POST","PATCH"])
def api(request,pk,page_id=None):
    token=authenticate(request,"knowledge:read" if request.method=="GET" else "knowledge:write")
    if isinstance(token,JsonResponse):
        token["Retry-After"]="60"
        return token
    if not token: return error("Unauthorized",401)
    project=Project.objects.filter(pk=pk,space=token.space).first()
    if not project: return error("Project not found",404)
    if request.method=="GET":
        if page_id:
            page=project.pages.filter(pk=page_id).first()
            return JsonResponse({"item":serialize(page)}) if page else error("Page not found",404)
        try:
            after=int(request.GET.get("after",0))
            if after<0: raise ValueError()
        except ValueError: return error("Invalid cursor")
        rows=list(project.pages.filter(pk__gt=after).order_by("pk")[:51])
        return JsonResponse({"items":[serialize(p) for p in rows[:50]],"next_after":str(rows[49].pk) if len(rows)>50 else None})
    if (request.method=="PATCH") != bool(page_id): return error("Invalid method",405)
    if len(request.body)>262144: return error("Request too large",413)
    try: data=json.loads(request.body)
    except (ValueError,UnicodeDecodeError): return error("Invalid JSON")
    if not isinstance(data,dict) or set(data)-{"title","body","version"}: return error("Invalid fields")
    with transaction.atomic():
        page=project.pages.select_for_update().filter(pk=page_id).first() if page_id else KnowledgePage(project=project)
        if not page: return error("Page not found",404)
        if page_id and data.get("version")!=page.version: return error("Version conflict",409)
        title=data.get("title",page.title)
        body=data.get("body",page.body)
        if not isinstance(title,str) or not 0<len(title.strip())<=200 or not isinstance(body,str) or len(body)>100000: return error("Invalid document")
        page.title=title.strip()
        page.body=body
        if page_id: page.version+=1
        page.save()
        record(page,"Integration: "+token.name)
    return JsonResponse({"item":serialize(page)},status=200 if page_id else 201)
