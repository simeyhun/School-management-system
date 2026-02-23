from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path('', views.report, name="report"),
    path('export/csv/', views.export_students_csv, name="export_students_csv"),
    path('export/pdf-view/', views.export_students_pdf_view, name="export_students_pdf_view"),
    
    path('requests/', views.admin_manage_report_requests, name="admin_manage_report_requests"),
    path('requests/<int:request_id>/respond/', views.admin_respond_report_request, name="admin_respond_report_request"),
]