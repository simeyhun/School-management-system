from django.urls import path
from . import views

app_name = "attendances"

urlpatterns = [
    # Student URLs
    path('request/', views.student_request_absence, name="student_request_absence"),
    path('history/', views.student_absence_history, name="student_absence_history"),
    path('cancel/<int:request_id>/', views.student_cancel_absence, name="student_cancel_absence"),
    
    # Teacher URLs
    path('manage/', views.teacher_manage_absences, name="teacher_manage_absences"),
    path('process/<int:request_id>/', views.teacher_process_absence, name="teacher_process_absence"),
    
    # Admin URLs
    path('admin/manage/', views.admin_manage_absences, name="admin_manage_absences"),
    path('admin/process/<int:request_id>/', views.admin_process_absence, name="admin_process_absence"),
]
