from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView  # Add this import

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', LoginView.as_view(template_name='accounts/login.html'), name='login'), 
    path('accounts/', include("apps.accounts.urls")),
    path('students/', include("apps.students.urls")),
    path('teachers/', include("apps.teachers.urls")),
    path('grades/', include("apps.grades.urls")),
    path('courses/', include("apps.courses.urls")),
    path('departments/', include("apps.departments.urls")),
    path('attendances/', include("apps.attendances.urls")),
    path('reports/', include("apps.reports.urls")),
]