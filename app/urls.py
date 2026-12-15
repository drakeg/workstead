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
