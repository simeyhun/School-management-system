from django.urls import path
from . import views

app_name = "teachers"

urlpatterns = [
    path('', views.teacher_dashboard, name="teacher_dashboard"),
    path('courses/', views.teacher_courses, name="teacher_courses"),
    path('courses/<int:course_id>/', views.teacher_course_detail, name="teacher_course_detail"),
    path('courses/<int:course_id>/attendance/', views.mark_attendance, name="mark_attendance"),
    path('courses/<int:course_id>/attendance/report/', views.teacher_attendance_report, name="teacher_attendance_report"),
    path('courses/<int:course_id>/grades/', views.add_grade, name="add_grade"),
    
    path('report-requests/', views.manage_report_requests, name="manage_report_requests"),
    path('report-requests/<int:request_id>/respond/', views.respond_report_request, name="respond_report_request"),

    # Admin Manage URL
    path('manage/', views.manage_teachers, name="manage_teachers"),
    path('add/', views.add_teacher, name="add_teacher"),
    path('edit/<int:teacher_id>/', views.edit_teacher, name="edit_teacher"),
    path('delete/<int:teacher_id>/', views.delete_teacher, name="delete_teacher"),
]

    