from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.forms import modelform_factory
from .models import Space, Membership, Project, Task
TaskForm = modelform_factory(Task,fields=["title","description","status","priority","due"])
def projects(user):
    return Project.objects.filter(space__membership__user=user)
def writable(user,project):
    return Membership.objects.filter(user=user,space=project.space,role__in=["owner","admin","member"]).exists()
@login_required
def home(request):
    return render(request,"home.html",{"projects":projects(request.user)})
@login_required
def board(request,pk):
    project=get_object_or_404(projects(request.user),pk=pk)
    return render(request,"board.html",{"project":project,"projects":projects(request.user),"columns":[(key,label,project.task_set.filter(status=key)) for key,label in Task.STATES],"write":writable(request.user,project)})
@login_required
def edit(request,pk,task_id=None):
    project=get_object_or_404(projects(request.user),pk=pk)
    if not writable(request.user,project): return HttpResponseForbidden()
    task=get_object_or_404(project.task_set,pk=task_id) if task_id else Task(project=project)
    form=TaskForm(request.POST or None,instance=task)
    if request.method=="POST" and form.is_valid():
        form.save()
        return redirect("board",pk=pk)
    return render(request,"edit.html",{"form":form,"project":project})
@login_required
@require_POST
def move(request,pk,task_id):
    project=get_object_or_404(projects(request.user),pk=pk)
    if not writable(request.user,project): return HttpResponseForbidden()
    task=get_object_or_404(project.task_set,pk=task_id)
    status=request.POST.get("status")
    if status not in dict(Task.STATES): return HttpResponseForbidden()
    task.status=status
    task.save()
    return redirect("board",pk=pk)
