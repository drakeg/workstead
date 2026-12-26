from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from workspace import views
urlpatterns=[path("admin/",admin.site.urls),path("login/",auth.LoginView.as_view(template_name="login.html")),path("logout/",auth.LogoutView.as_view()),path("",views.home,name="home"),path("projects/<int:pk>/",views.board,name="board"),path("projects/<int:pk>/new/",views.edit,name="new"),path("projects/<int:pk>/tasks/<int:task_id>/",views.edit,name="edit"),path("projects/<int:pk>/tasks/<int:task_id>/move/",views.move,name="move")]

urlpatterns += [path("spaces/new/",views.space_create,name="space_create"),path("spaces/<int:pk>/",views.space_detail,name="space"),path("spaces/<int:pk>/projects/new/",views.project_create,name="project_create"),path("spaces/<int:pk>/members/add/",views.member_add,name="member_add"),path("spaces/<int:pk>/members/<int:member_id>/remove/",views.member_remove,name="member_remove")]
urlpatterns += [path("health/",views.health,name="health")]
urlpatterns += [path("setup/",views.setup,name="setup")]
urlpatterns += [path("settings/",views.configuration,name="configuration")]
from workspace.install import installation_diagnostics
urlpatterns += [path("installation/",installation_diagnostics,name="installation_diagnostics")]

from workspace import ecosystem
urlpatterns += [path("api/v1/projects/",ecosystem.projects_api), path("api/v1/tasks/",ecosystem.tasks_api), path("api/v1/tasks/<int:task_id>/",ecosystem.task_api), path("api/v1/tasks/<int:task_id>/references/<slug:provider>/",ecosystem.task_reference_api)]

from workspace import integration_admin
urlpatterns += [path("spaces/<int:space_id>/integrations/",integration_admin.credentials,name="integration_credentials"), path("spaces/<int:space_id>/integrations/<int:token_id>/revoke/",integration_admin.revoke,name="integration_revoke")]

from workspace import knowledge
urlpatterns += [path("projects/<int:pk>/knowledge/",knowledge.index,name="knowledge_index"),path("projects/<int:pk>/knowledge/new/",knowledge.edit,name="knowledge_new"),path("projects/<int:pk>/knowledge/<int:page_id>/",knowledge.edit,name="knowledge_edit"),path("api/v1/projects/<int:pk>/pages/",knowledge.api),path("api/v1/projects/<int:pk>/pages/<int:page_id>/",knowledge.api)]

from workspace import connect
urlpatterns += [path("connect/",connect.approve,name="connect"),path("api/v1/connect/token/",connect.token_api)]
