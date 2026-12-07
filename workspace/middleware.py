from django.shortcuts import redirect
class FirstRunMiddleware:
    def __init__(self,get_response):
        self.get_response=get_response
    def __call__(self,request):
        if request.path not in ("/setup/","/health/") and not request.path.startswith("/static/"):
            from .views import setup_required
            if setup_required():
                return redirect("/setup/")
        return self.get_response(request)
