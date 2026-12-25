from django.conf import settings
from django.shortcuts import redirect
from django.db.utils import DatabaseError
class FirstRunMiddleware:
    def __init__(self,get_response):
        self.get_response=get_response
    def __call__(self,request):
        if request.path not in ("/health/","/installation/") and not request.path.startswith("/static/"):
            if settings.MISSING_SETTINGS:
                return redirect("/installation/")
            from .views import setup_required
            try:
                required=setup_required()
            except DatabaseError:
                return redirect("/installation/")
            if required and request.path != "/setup/":
                return redirect("/setup/")
        return self.get_response(request)
