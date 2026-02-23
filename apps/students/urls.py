from django.urls import path
from . import views

app_name = "students"

urlpatterns = [
    path('', views.student_dashboard, name="student_dashboard"),
    path('courses/', views.student_courses, name="student_courses"),
    path('attendance/', views.student_attendance, name="student_attendance"),
    path('grades/', views.student_grades, name="student_grades"),
    path('report/', views.student_report, name="student_report"),
    path('report/download/', views.download_report, name="download_report"),
    
    # Admin Manage URL
    path('manage/', views.manage_students, name="manage_students"),
    path('add/', views.add_student, name="add_student"),
    path('edit/<int:student_id>/', views.edit_student, name="edit_student"),
    path('delete/<int:student_id>/', views.delete_student, name="delete_student"),
]
