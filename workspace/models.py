from django.db import models
from django.conf import settings
class Space(models.Model):
    name = models.CharField(max_length=120)
    def __str__(self): return self.name
class Membership(models.Model):
    space = models.ForeignKey(Space,on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    role = models.CharField(max_length=10,choices=[("owner","Owner"),("admin","Admin"),("member","Member"),("viewer","Viewer")])
    class Meta:
        constraints = [models.UniqueConstraint(fields=["space","user"],name="unique_membership")]
class Project(models.Model):
    space = models.ForeignKey(Space,on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    def __str__(self): return self.name
class Task(models.Model):
    STATES = [("backlog","Backlog"),("todo","To do"),("doing","In progress"),("done","Done")]
    project = models.ForeignKey(Project,on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=10,choices=STATES,default="backlog")
    priority = models.CharField(max_length=10,choices=[("low","Low"),("normal","Normal"),("high","High")],default="normal")
    due = models.DateField(null=True,blank=True)
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True)
    labels = models.CharField(max_length=250,blank=True)
    position = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

class Installation(models.Model):
    initialized = models.BooleanField(default=False)

class SiteConfiguration(models.Model):
    name = models.CharField(max_length=120,default="Workstead")
    organization = models.CharField(max_length=120,blank=True)
    timezone = models.CharField(max_length=64,default="UTC")
    contact_email = models.EmailField(blank=True)
    def __str__(self):
        return self.name

class TaskEvent(models.Model):
    task = models.ForeignKey(Task,on_delete=models.CASCADE,related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True)
    action = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)

# Integration models are defined separately to keep public API logic isolated.
from .ecosystem import IntegrationToken, ExternalReference
from .connect import ConnectCode

class KnowledgePage(models.Model):
    project = models.ForeignKey(Project,on_delete=models.CASCADE,related_name="pages")
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    updated = models.DateTimeField(auto_now=True)
    version = models.PositiveIntegerField(default=1)

class KnowledgeRevision(models.Model):
    page = models.ForeignKey(KnowledgePage,on_delete=models.CASCADE,related_name="revisions")
    version = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    author = models.CharField(max_length=150)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["page","version"],name="unique_knowledge_revision")]
