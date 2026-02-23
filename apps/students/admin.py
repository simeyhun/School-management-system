from django.contrib import admin
from .models import *
# Register your models here.

class StudentPanel(admin.ModelAdmin):
    list_display = (
        'student_code',
        'full_name',
        'gender',
        'phone',
        'created_at',
    )

    search_fields = (
        'student_code',
        'full_name',
        'user__username',
        'user__email',
    )

    list_filter = (
        'gender',
        'created_at',
    )

    ordering = ('student_code',)



admin.site.register(Student, StudentPanel)