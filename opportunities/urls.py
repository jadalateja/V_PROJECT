from django.urls import path
from . import views

urlpatterns = [
    path("", views.pipeline, name="pipeline"),
    path("new/", views.opportunity_create, name="opportunity_create"),
    path("<int:pk>/edit/", views.opportunity_edit, name="opportunity_edit"),
    path("<int:pk>/delete/", views.opportunity_delete, name="opportunity_delete"),
]
