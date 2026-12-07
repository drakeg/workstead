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
    updated = models.DateTimeField(auto_now=True)

class Installation(models.Model):
    initialized = models.BooleanField(default=False)
