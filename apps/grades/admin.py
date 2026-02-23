from django.contrib import admin
from .models import Grade

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('get_student', 'get_course', 'midterm_score', 'final_score', 'total_score', 'grade_letter', 'gpa')
    search_fields = ('enrollment__student__full_name', 'enrollment__course__course_code')
    list_filter = ('grade_letter',)
    
    def get_student(self, obj):
        return obj.enrollment.student.full_name
    get_student.short_description = 'Student'

    def get_course(self, obj):
        return obj.enrollment.course.course_code
    get_course.short_description = 'Course Code'