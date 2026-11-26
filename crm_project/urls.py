from django.contrib import admin
from django.urls import include, path
from reports.views import dashboard

handler403 = "crm_project.views.permission_denied"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard, name="dashboard"),
    path("accounts/", include("accounts.urls")),
    path("customers/", include("customers.urls")),
    path("leads/", include("leads.urls")),
    path("opportunities/", include("opportunities.urls")),
    path("activities/", include("activities.urls")),
    path("tickets/", include("tickets.urls")),
    path("reports/", include("reports.urls")),
]
