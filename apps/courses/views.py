from django.shortcuts import render, redirect, get_object_or_404
from apps.accounts.decorators import admin_required
from .models import Course, Enrollment, CourseSchedule
from .forms import CourseForm, EnrollmentForm, CourseScheduleForm
from django.contrib import messages
from django.db.models import Q

# Create your views here.
def course(request):
    return redirect("index")

# --- Admin Views ---
@admin_required
def manage_courses(request):
    courses = Course.objects.all().select_related('teacher', 'department').order_by('-created_at')
    
    q = request.GET.get('q')
    
    if q:
        courses = courses.filter(
            Q(course_name__icontains=q) |
            Q(course_code__icontains=q) |
            Q(teacher__full_name__icontains=q) |
            Q(department__name__icontains=q) |
            Q(enrollment__student__full_name__icontains=q)
        ).distinct()

    return render(request, "admin/manage_courses.html", {"courses": courses, "search_query": q})

@admin_required
def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('courses:manage_courses')
    else:
        form = CourseForm()
    return render(request, "admin/add_course.html", {"form": form})

@admin_required
def edit_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, f"Course {course.course_name} updated successfully.")
            return redirect('courses:manage_courses')
    else:
        form = CourseForm(instance=course)
    
    return render(request, "admin/edit_course.html", {"form": form, "course": course})

@admin_required
def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == 'POST':
        course.delete()
        messages.success(request, f"Course {course.course_name} deleted successfully.")
        return redirect('courses:manage_courses')
    
    return render(request, "admin/delete_course_confirm.html", {"course": course})

@admin_required
def manage_enrollments(request):
    enrollments = Enrollment.objects.all().select_related('student', 'course').order_by('-enrolled_at')

    # Get filter options (distinct values from DB)
    semesters = Enrollment.objects.values_list('semester', flat=True).distinct().order_by('semester')
    years = Enrollment.objects.values_list('academic_year', flat=True).distinct().order_by('-academic_year')

    # Get Query Parameters
    q = request.GET.get('q')
    semester_filter = request.GET.get('semester')
    year_filter = request.GET.get('year')

    # Apply Search
    if q:
        enrollments = enrollments.filter(
            Q(student__full_name__icontains=q) |
            Q(student__student_code__icontains=q) |
            Q(course__course_name__icontains=q) |
            Q(course__course_code__icontains=q)
        )
    
    # Apply Filters
    if semester_filter:
        enrollments = enrollments.filter(semester=semester_filter)
    
    if year_filter:
        enrollments = enrollments.filter(academic_year=year_filter)

    return render(request, "admin/manage_enrollments.html", {
        "enrollments": enrollments,
        "semesters": semesters,
        "years": years,
        "selected_semester": semester_filter,
        "selected_year": year_filter,
        "search_query": q
    })

@admin_required
def enroll_student(request):
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('courses:manage_enrollments')
    else:
        form = EnrollmentForm()
    return render(request, "admin/enroll_student.html", {"form": form})

@admin_required
def edit_enrollment(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    if request.method == 'POST':
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, "Enrollment updated successfully.")
            return redirect('courses:manage_enrollments')
    else:
        form = EnrollmentForm(instance=enrollment)
    
    return render(request, "admin/edit_enrollment.html", {"form": form, "enrollment": enrollment})

@admin_required
def delete_enrollment(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    if request.method == 'POST':
        enrollment.delete()
        messages.success(request, "Enrollment deleted successfully.")
        return redirect('courses:manage_enrollments')
    
    return render(request, "admin/delete_enrollment_confirm.html", {"enrollment": enrollment})

# --- Schedule Views ---

@admin_required
def manage_schedules(request):
    schedules = CourseSchedule.objects.all().select_related('course').order_by('day_of_week', 'start_time')
    return render(request, "admin/manage_schedules.html", {"schedules": schedules})

@admin_required
def add_schedule(request):
    if request.method == 'POST':
        form = CourseScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Schedule added successfully.")
            return redirect('courses:manage_schedules')
    else:
        form = CourseScheduleForm()
    return render(request, "admin/add_schedule.html", {"form": form})

@admin_required
def edit_schedule(request, schedule_id):
    schedule = get_object_or_404(CourseSchedule, id=schedule_id)
    if request.method == 'POST':
        form = CourseScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            messages.success(request, "Schedule updated successfully.")
            return redirect('courses:manage_schedules')
    else:
        form = CourseScheduleForm(instance=schedule)
    return render(request, "admin/edit_schedule.html", {"form": form, "schedule": schedule})

@admin_required
def delete_schedule(request, schedule_id):
    schedule = get_object_or_404(CourseSchedule, id=schedule_id)
    if request.method == 'POST':
        schedule.delete()
        messages.success(request, "Schedule deleted successfully.")
        return redirect('courses:manage_schedules')
    return render(request, "admin/delete_schedule_confirm.html", {"schedule": schedule})
