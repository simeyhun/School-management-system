from django.urls import path
from . import views

app_name = "courses"

urlpatterns = [
    # Admin Manage URL
    path('manage/', views.manage_courses, name="manage_courses"),
    path('add/', views.add_course, name="add_course"),
    path('edit/<int:course_id>/', views.edit_course, name="edit_course"),
    path('delete/<int:course_id>/', views.delete_course, name="delete_course"),

    path('enrollments/', views.manage_enrollments, name="manage_enrollments"),
    path('enroll/', views.enroll_student, name="enroll_student"),
    path('enrollments/edit/<int:enrollment_id>/', views.edit_enrollment, name="edit_enrollment"),
    path('enrollments/delete/<int:enrollment_id>/', views.delete_enrollment, name="delete_enrollment"),

    # Schedules
    path('schedules/', views.manage_schedules, name="manage_schedules"),
    path('schedules/add/', views.add_schedule, name="add_schedule"),
    path('schedules/edit/<int:schedule_id>/', views.edit_schedule, name="edit_schedule"),
    path('schedules/delete/<int:schedule_id>/', views.delete_schedule, name="delete_schedule"),
]
