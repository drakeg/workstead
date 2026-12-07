from .models import Space, Project
def navigation(request):
    if not request.user.is_authenticated:
        return {}
    return {"nav_spaces":Space.objects.filter(membership__user=request.user).order_by("name"),"nav_projects":Project.objects.filter(space__membership__user=request.user).select_related("space").order_by("space__name","name")}
