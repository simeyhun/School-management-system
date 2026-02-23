from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import admin_required, teacher_required
from .models import Teacher
from apps.courses.models import Course, Enrollment
from apps.attendances.models import Attendance
from apps.grades.models import Grade
from apps.reports.models import ReportRequest
from datetime import date
from .forms import TeacherForm, TeacherEditForm
from django.contrib import messages
from django.db.models import Q

def get_teacher(user):
    try:
        return Teacher.objects.get(user=user)
    except Teacher.DoesNotExist:
        return None

# --- Teacher Views ---

@teacher_required
def teacher_dashboard(request):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    courses_count = Course.objects.filter(teacher=teacher).count()
    return render(request, "teachers/dashboard.html", {"teacher": teacher, "courses_count": courses_count})

@teacher_required
def teacher_courses(request):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    courses = Course.objects.filter(teacher=teacher)
    return render(request, "teachers/courses.html", {"teacher": teacher, "courses": courses})

@teacher_required
def teacher_course_detail(request, course_id):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    course = get_object_or_404(Course, id=course_id, teacher=teacher)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    
    student_data = []
    for enroll in enrollments:
        # Get grade
        grade = Grade.objects.filter(enrollment=enroll).first()
        
        # Get attendance summary
        total_attendance = Attendance.objects.filter(enrollment=enroll).count()
        present_count = Attendance.objects.filter(enrollment=enroll, status='Present').count()
        attendance_percentage = (present_count / total_attendance * 100) if total_attendance > 0 else 0
        
        student_data.append({
            'enrollment': enroll,
            'grade': grade,
            'attendance_percentage': round(attendance_percentage, 1),
            'total_attendance': total_attendance,
            'present_count': present_count
        })

    return render(request, "teachers/course_detail.html", {
        "teacher": teacher, 
        "course": course, 
        "student_data": student_data
    })

@teacher_required
def mark_attendance(request, course_id):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    course = get_object_or_404(Course, id=course_id, teacher=teacher)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    today = date.today()

    if request.method == "POST":
        for enrollment in enrollments:
            status = request.POST.get(f"status_{enrollment.id}")
            if status:
                Attendance.objects.update_or_create(
                    enrollment=enrollment,
                    date=today,
                    defaults={'status': status}
                )
        return redirect("teachers:teacher_course_detail", course_id=course.id)

    return render(request, "teachers/mark_attendance.html", {"teacher": teacher, "course": course, "enrollments": enrollments, "today": today})

@teacher_required
def add_grade(request, course_id):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    course = get_object_or_404(Course, id=course_id, teacher=teacher)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')

    if request.method == "POST":
        for enrollment in enrollments:
            midterm = request.POST.get(f"midterm_{enrollment.id}")
            final = request.POST.get(f"final_{enrollment.id}")
            
            if midterm and final:
                midterm = float(midterm)
                final = float(final)
                total = midterm + final
                if total >= 90: grade_letter, gpa = "A", 4.0
                elif total >= 80: grade_letter, gpa = "B", 3.0
                elif total >= 70: grade_letter, gpa = "C", 2.0
                elif total >= 60: grade_letter, gpa = "D", 1.0
                else: grade_letter, gpa = "F", 0.0

                Grade.objects.update_or_create(
                    enrollment=enrollment,
                    defaults={
                        'midterm_score': midterm,
                        'final_score': final,
                        'total_score': total,
                        'grade_letter': grade_letter,
                        'gpa': gpa
                    }
                )
        return redirect("teachers:teacher_course_detail", course_id=course.id)

    enrollments_with_grades = []
    for enrollment in enrollments:
        grade = Grade.objects.filter(enrollment=enrollment).first()
        enrollments_with_grades.append({"enrollment": enrollment, "grade": grade})

    return render(request, "teachers/add_grade.html", {"teacher": teacher, "course": course, "enrollments_with_grades": enrollments_with_grades})

@teacher_required
def teacher_attendance_report(request, course_id):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    course = get_object_or_404(Course, id=course_id, teacher=teacher)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    
    # Get all unique dates for attendance in this course
    dates = Attendance.objects.filter(enrollment__course=course).values_list('date', flat=True).distinct().order_by('-date')
    
    attendance_data = []
    for enroll in enrollments:
        records = []
        for d in dates:
            record = Attendance.objects.filter(enrollment=enroll, date=d).first()
            records.append({'date': d, 'status': record.status if record else '-'})
        
        attendance_data.append({
            'student': enroll.student,
            'records': records
        })

    return render(request, "teachers/attendance_report.html", {
        "teacher": teacher,
        "course": course,
        "dates": dates,
        "attendance_data": attendance_data
    })

@teacher_required
def manage_report_requests(request):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    # Teachers can see requests from students enrolled in their courses
    my_courses = Course.objects.filter(teacher=teacher)
    enrolled_student_ids = Enrollment.objects.filter(course__in=my_courses).values_list('student_id', flat=True).distinct()
    
    requests = ReportRequest.objects.filter(student_id__in=enrolled_student_ids).order_by('-request_date')
    
    return render(request, "teachers/manage_report_requests.html", {
        "teacher": teacher,
        "report_requests": requests
    })

@teacher_required
def respond_report_request(request, request_id):
    report_request = get_object_or_404(ReportRequest, id=request_id)
    
    if request.method == "POST":
        action = request.POST.get("action")
        reason = request.POST.get("reason", "")
        
        if action == "approve":
            report_request.status = "approved"
            messages.success(request, f"Report request for {report_request.student.full_name} approved.")
        elif action == "reject":
            report_request.status = "rejected"
            report_request.rejection_reason = reason
            messages.warning(request, f"Report request for {report_request.student.full_name} rejected.")
            
        report_request.approver = request.user
        report_request.save()
        
    return redirect("teachers:manage_report_requests")

# --- Admin Views ---

@admin_required
def manage_teachers(request):
    teachers = Teacher.objects.all().select_related('department', 'user').order_by('-created_at')
    
    q = request.GET.get('q')
    if q:
        teachers = teachers.filter(
            Q(full_name__icontains=q) |
            Q(teacher_code__icontains=q) |
            Q(department__name__icontains=q) |
            Q(user__email__icontains=q)
        )
    
    return render(request, "admin/manage_teachers.html", {"teachers": teachers, "search_query": q})

@admin_required
def add_teacher(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers:manage_teachers')
    else:
        form = TeacherForm()
    
    return render(request, "admin/add_teacher.html", {"form": form})

@admin_required
def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    if request.method == 'POST':
        form = TeacherEditForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, f"Teacher {teacher.full_name} updated successfully.")
            return redirect('teachers:manage_teachers')
    else:
        form = TeacherEditForm(instance=teacher)
    
    return render(request, "admin/edit_teacher.html", {"form": form, "teacher": teacher})

@admin_required
def delete_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    if request.method == 'POST':
        user = teacher.user
        teacher.delete()
        user.delete() 
        messages.success(request, f"Teacher {teacher.full_name} deleted successfully.")
        return redirect('teachers:manage_teachers')
    
    return render(request, "admin/delete_teacher_confirm.html", {"teacher": teacher})
