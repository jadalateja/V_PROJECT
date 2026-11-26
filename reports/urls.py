from django.urls import path
from . import views

urlpatterns = [
    path("", views.report_index, name="report_index"),
    path("export/<str:dataset>.csv", views.export_csv, name="export_csv"),
]
