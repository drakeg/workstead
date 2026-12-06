from django.contrib import admin
from .models import Space, Membership, Project, Task
admin.site.register([Space, Membership, Project, Task])
