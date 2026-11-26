from django.urls import path
from customers.views import lead_detail
from . import views

urlpatterns = [
    path("", views.lead_list, name="lead_list"),
    path("new/", views.lead_create, name="lead_create"),
    path("import/", views.lead_import, name="lead_import"),
    path("<int:pk>/", lead_detail, name="lead_detail"),
    path("<int:pk>/edit/", views.lead_edit, name="lead_edit"),
    path("<int:pk>/assign/", views.lead_assign, name="lead_assign"),
    path("<int:pk>/convert/", views.lead_convert, name="lead_convert"),
]
