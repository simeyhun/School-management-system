from django.contrib import admin
from .models import Attendance

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('get_student', 'get_course', 'date', 'status')
    search_fields = ('enrollment__student__full_name', 'enrollment__course__course_name')
    list_filter = ('status', 'date')
    ordering = ('-date',)

    def get_student(self, obj):
        return obj.enrollment.student.full_name
    get_student.short_description = 'Student'

    def get_course(self, obj):
        return obj.enrollment.course.course_name
    get_course.short_description = 'Course'