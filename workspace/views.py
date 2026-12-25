from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.forms import modelform_factory
from django.db.models import Count, Q
from django.utils import timezone
from .models import Space, Membership, Project, Task, TaskEvent
TaskForm = modelform_factory(Task,fields=["title","description","status","priority","due","assignee","labels"])
def projects(user):
    return Project.objects.filter(space__membership__user=user)
def writable(user,project):
    return Membership.objects.filter(user=user,space=project.space,role__in=["owner","admin","member"]).exists()
@login_required
def home(request):
    items = Task.objects.filter(project__space__membership__user=request.user)
    return render(request,"home.html",{"projects":projects(request.user).annotate(total=Count("task"),done=Count("task",filter=Q(task__status="done"))),"spaces":Space.objects.filter(membership__user=request.user),"recent":items.select_related("project").order_by("-updated")[:8],"open_count":items.exclude(status="done").count(),"due_count":items.exclude(status="done").filter(due__lte=timezone.localdate()).count()})
@login_required
def board(request,pk):
    project=get_object_or_404(projects(request.user),pk=pk)
    items=project.task_set.select_related("assignee").order_by("position","pk")
    query=request.GET.get("q","").strip()
    if query: items=items.filter(Q(title__icontains=query)|Q(description__icontains=query)|Q(labels__icontains=query))
    return render(request,"board.html",{"project":project,"projects":projects(request.user),"columns":[(key,label,items.filter(status=key)) for key,label in Task.STATES],"write":writable(request.user,project),"items":items,"query":query,"list_view":request.GET.get("view")=="list"})
@login_required
def edit(request,pk,task_id=None):
    project=get_object_or_404(projects(request.user),pk=pk)
    if not writable(request.user,project):
        if task_id and request.method=="GET": return render(request,"task_read.html",{"project":project,"task":get_object_or_404(project.task_set,pk=task_id)})
        return HttpResponseForbidden()
    task=get_object_or_404(project.task_set,pk=task_id) if task_id else Task(project=project)
    form=TaskForm(request.POST or None,instance=task)
    form.fields["assignee"].queryset=get_user_model().objects.filter(membership__space=project.space,is_active=True)
    if request.method=="POST" and form.is_valid():
        with transaction.atomic():
            saved=form.save()
            TaskEvent.objects.create(task=saved,actor=request.user,action="Updated task" if task_id else "Created task")
        return redirect("board",pk=pk)
    return render(request,"edit.html",{"form":form,"project":project,"task":task})
@login_required
@require_POST
def move(request,pk,task_id):
    project=get_object_or_404(projects(request.user),pk=pk)
    if not writable(request.user,project): return HttpResponseForbidden()
    task=get_object_or_404(project.task_set,pk=task_id)
    status=request.POST.get("status")
    if status not in dict(Task.STATES): return HttpResponseForbidden()
    with transaction.atomic():
        Project.objects.select_for_update().get(pk=project.pk)
        siblings=list(project.task_set.filter(status=status).exclude(pk=task.pk).order_by("position","pk"))
        before=request.POST.get("before","")
        index=next((i for i,t in enumerate(siblings) if str(t.pk)==before),len(siblings))
        siblings.insert(index,task)
        previous=task.status
        task.status=status
        task.save()
        for i,item in enumerate(siblings): item.position=i
        Task.objects.bulk_update(siblings,["position"])
        TaskEvent.objects.create(task=task,actor=request.user,action=f"Moved from {previous} to {status}")
    return redirect("board",pk=pk)

from django import forms
from django.contrib.auth import get_user_model
from django.db import transaction

class SpaceForm(forms.ModelForm):
    class Meta:
        model = Space
        fields = ["name"]

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name"]

class MemberForm(forms.Form):
    username = forms.CharField(max_length=150)
    role = forms.ChoiceField(choices=[("admin","Admin"),("member","Member"),("viewer","Viewer")])

@login_required
def space_create(request):
    form = SpaceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            space = form.save()
            Membership.objects.create(space=space,user=request.user,role="owner")
        return redirect("space",pk=space.pk)
    return render(request,"manage_form.html",{"form":form,"heading":"Create workspace"})

def space_membership(request,pk):
    return get_object_or_404(Membership.objects.select_related("space"),space_id=pk,user=request.user)

@login_required
def space_detail(request,pk):
    membership = space_membership(request,pk)
    return render(request,"space.html",{"space":membership.space,"membership":membership,"members":Membership.objects.filter(space_id=pk).select_related("user"),"can_manage":membership.role in ("owner","admin"),"space_projects":Project.objects.filter(space_id=pk).annotate(total=Count("task"),done=Count("task",filter=Q(task__status="done")))})

@login_required
def project_create(request,pk):
    membership = space_membership(request,pk)
    if membership.role not in ("owner","admin"): return HttpResponseForbidden()
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.space = membership.space
        project.save()
        return redirect("board",pk=project.pk)
    return render(request,"manage_form.html",{"form":form,"heading":"Create project"})

@login_required
def member_add(request,pk):
    membership = space_membership(request,pk)
    if membership.role not in ("owner","admin"): return HttpResponseForbidden()
    form = MemberForm(request.POST or None)
    if membership.role == "admin":
        form.fields["role"].choices = [("member","Member"),("viewer","Viewer")]
    if request.method == "POST" and form.is_valid():
        user = get_user_model().objects.filter(username=form.cleaned_data["username"],is_active=True).first()
        if not user:
            form.add_error("username","No active account with that username.")
        elif Membership.objects.filter(space_id=pk,user=user).exists():
            form.add_error("username","This account is already a member.")
        else:
            Membership.objects.get_or_create(space_id=pk,user=user,defaults={"role":form.cleaned_data["role"]})
            return redirect("space",pk=pk)
    return render(request,"manage_form.html",{"form":form,"heading":"Add existing account"})

@login_required
@require_POST
def member_remove(request,pk,member_id):
    with transaction.atomic():
        membership = space_membership(request,pk)
        target = get_object_or_404(Membership.objects.select_for_update(),space_id=pk,pk=member_id)
        if membership.role not in ("owner","admin") or target.role == "owner" or (membership.role == "admin" and target.role == "admin"):
            return HttpResponseForbidden()
        target.delete()
    return redirect("space",pk=pk)

def health(request):
    from django.db import connection
    from django.http import JsonResponse
    from django.conf import settings
    if settings.MISSING_SETTINGS:
        return JsonResponse({"status":"unavailable"},status=503)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status":"unavailable"},status=503)
    return JsonResponse({"status":"ok"})

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from .models import Installation

class SetupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    workspace_name = forms.CharField(max_length=120,label="Workspace name")
    class Meta(UserCreationForm.Meta):
        fields = ("username","email")

def setup_required():
    return not Installation.objects.filter(pk=1,initialized=True).exists() and not get_user_model().objects.exists()

def setup(request):
    if not setup_required():
        return redirect("/login/")
    from django.conf import settings
    if settings.SETUP_CODE_REQUIRED and not settings.SETUP_CODE:
        return render(request,"setup.html",{"code_missing":True},status=503)
    form = SetupForm(request.POST or None)
    if settings.SETUP_CODE_REQUIRED:
        form.fields["setup_code"] = forms.CharField(widget=forms.PasswordInput,help_text="The SETUP_CODE value from this site's hosting settings.")
        form.order_fields(["setup_code"])
    valid = request.method == "POST" and form.is_valid()
    if valid and settings.SETUP_CODE_REQUIRED:
        from django.utils.crypto import constant_time_compare
        if not constant_time_compare(form.cleaned_data["setup_code"],settings.SETUP_CODE):
            form.add_error("setup_code","That setup code is not right.")
            valid = False
    if valid:
        with transaction.atomic():
            # Conditional update serializes concurrent bootstrap attempts on the singleton.
            if get_user_model().objects.exists() or not Installation.objects.filter(pk=1,initialized=False).update(initialized=True):
                return redirect("/login/")
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.is_staff = True
            user.is_superuser = True
            user.save()
            space = Space.objects.create(name=form.cleaned_data["workspace_name"])
            Membership.objects.create(space=space,user=user,role="owner")
        login(request,user)
        return redirect("space",pk=space.pk)
    return render(request,"setup.html",{"form":form})

from .models import SiteConfiguration
from zoneinfo import available_timezones

class SiteConfigurationForm(forms.ModelForm):
    timezone = forms.ChoiceField(choices=[(z,z) for z in sorted(available_timezones())])
    class Meta:
        model = SiteConfiguration
        fields = ("name","organization","timezone","contact_email")

@login_required
def configuration(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    config,_ = SiteConfiguration.objects.get_or_create(pk=1)
    form = SiteConfigurationForm(request.POST or None,instance=config)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("configuration")
    return render(request,"configuration.html",{"form":form})
