from django.contrib import admin
from .models import Course, Enrollment

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'course_name', 'credit', 'teacher', 'created_at')
    search_fields = ('course_code', 'course_name', 'teacher__full_name')
    list_filter = ('credit', 'teacher')
    ordering = ('course_code',)

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'semester', 'academic_year', 'enrolled_at')
    search_fields = ('student__full_name', 'student__student_code', 'course__course_name', 'course__course_code')
    list_filter = ('semester', 'academic_year', 'course')
    ordering = ('-enrolled_at',)