from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from workspace import views
urlpatterns=[path("admin/",admin.site.urls),path("login/",auth.LoginView.as_view(template_name="login.html")),path("logout/",auth.LogoutView.as_view()),path("",views.home,name="home"),path("projects/<int:pk>/",views.board,name="board"),path("projects/<int:pk>/new/",views.edit,name="new"),path("projects/<int:pk>/tasks/<int:task_id>/",views.edit,name="edit"),path("projects/<int:pk>/tasks/<int:task_id>/move/",views.move,name="move")]
