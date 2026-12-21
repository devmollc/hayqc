from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from apps.core import views as core_views
from config.health import health_check

admin.site.site_header = "HayQC Administration"
admin.site.site_title = "HayQC Admin"
admin.site.index_title = "Dashboard"

urlpatterns = [
    path("ht/", health_check),
    # Admin sign-in goes through the rate-limited staff login; the admin's own
    # form has no limit.
    path("admin/login/", RedirectView.as_view(pattern_name="accounts:login", query_string=True)),
    path("admin/", admin.site.urls),
    path("help/", core_views.help_page, name="help"),
    path("accounts/", include("apps.accounts.urls")),
    path("api/", include("apps.testbench.api_urls")),
    # Last: it claims "/<slug>/", so an application slug that equals one of the paths
    # above (admin, help, accounts, api, ht) is shadowed by that path.
    path("", include("apps.testbench.urls")),
]

if settings.DEBUG:
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
