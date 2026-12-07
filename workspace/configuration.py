from .models import SiteConfiguration
def site_configuration(request):
    if not request.user.is_authenticated:
        return {}
    return {"site_config":SiteConfiguration.objects.filter(pk=1).first()}
