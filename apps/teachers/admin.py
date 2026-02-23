from django.contrib import admin
from .models import Teacher

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_code', 'full_name', 'department', 'phone', 'created_at')
    search_fields = ('teacher_code', 'full_name', 'department', 'user__username', 'user__email')
    list_filter = ('department', 'created_at')
    ordering = ('teacher_code',)