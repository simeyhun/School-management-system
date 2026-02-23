from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import admin_required, student_required
from .forms import StudentForm, StudentEditForm

from apps.students.models import Student
from apps.courses.models import Enrollment
from apps.attendances.models import Attendance
from apps.grades.models import Grade
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone

# --- Student Views ---

@student_required
def student_dashboard(request):
    student = Student.objects.get(user=request.user)
    enrollments_count = Enrollment.objects.filter(student=student).count()
    
    # Calculate overall attendance
    total_attendance = Attendance.objects.filter(enrollment__student=student).count()
    present_count = Attendance.objects.filter(enrollment__student=student, status='Present').count()
    overall_attendance = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    context = {
        "student": student,
        "enrollments_count": enrollments_count,
        "overall_attendance": round(overall_attendance, 1)
    }
    return render(request, "students/dashboard.html", context)

@student_required
def student_courses(request):
    student = Student.objects.get(user=request.user)
    enrollments = Enrollment.objects.filter(student=student).select_related('course', 'course__teacher')
    return render(request, "students/courses.html", {"student": student, "enrollments": enrollments})

@student_required
def student_attendance(request):
    student = Student.objects.get(user=request.user)
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    attendance_summary = []
    
    for enrollment in enrollments:
        records = Attendance.objects.filter(enrollment=enrollment).order_by('-date')
        total = records.count()
        present = records.filter(status='Present').count()
        percentage = (present / total * 100) if total > 0 else 0
        
        attendance_summary.append({
            "course": enrollment.course,
            "records": records,
            "percentage": round(percentage, 1),
            "total": total,
            "present": present
        })
        
    return render(request, "students/attendance.html", {"student": student, "attendance_summary": attendance_summary})

@student_required
def student_grades(request):
    student = Student.objects.get(user=request.user)
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    grades_data = []
    total_gpa = 0
    graded_courses = 0
    
    # Calculate total credits from courses that have been graded
    total_credits = 0
    
    for enrollment in enrollments:
        grade = Grade.objects.filter(enrollment=enrollment).first()
        if grade:
            total_gpa += grade.gpa
            graded_courses += 1
            total_credits += enrollment.course.credit
        
        grades_data.append({
            "course": enrollment.course,
            "grade": grade,
            "semester": enrollment.semester,
            "year": enrollment.academic_year
        })
    
    overall_gpa = (total_gpa / graded_courses) if graded_courses > 0 else 0
    
    # Determine academic standing
    if overall_gpa >= 3.5:
        standing = "Dean's List"
    elif overall_gpa >= 2.0:
        standing = "Good Standing"
    elif graded_courses > 0:
        standing = "Academic Probation"
    else:
        standing = "New Student"
    
    return render(request, "students/grades.html", {
        "student": student, 
        "grades_data": grades_data,
        "overall_gpa": round(overall_gpa, 2),
        "total_credits": total_credits,
        "standing": standing
    })

@student_required
def student_report(request):
    student = Student.objects.get(user=request.user)
    # Direct access enabled, no request logic needed
    return render(request, "students/report.html", {
        "student": student,
        "can_download": True
    })

@student_required
def download_report(request):
    student = Student.objects.get(user=request.user)
    
    # No permission check needed anymore
    
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    
    report_data = []
    total_gpa = 0
    graded_courses = 0
    total_credits = 0

    for enrollment in enrollments:
        grade = Grade.objects.filter(enrollment=enrollment).first()
        
        # Attendance stats
        total_attendance = Attendance.objects.filter(enrollment=enrollment).count()
        present_count = Attendance.objects.filter(enrollment=enrollment, status='Present').count()
        attendance_pct = (present_count / total_attendance * 100) if total_attendance > 0 else 0

        if grade:
            total_gpa += grade.gpa
            graded_courses += 1
            total_credits += enrollment.course.credit
        
        report_data.append({
            "course": enrollment.course,
            "grade": grade,
            "attendance_pct": round(attendance_pct, 1),
            "semester": enrollment.semester,
            "year": enrollment.academic_year
        })

    overall_gpa = (total_gpa / graded_courses) if graded_courses > 0 else 0

    return render(request, "students/report_pdf.html", {
        "student": student,
        "report_data": report_data,
        "overall_gpa": round(overall_gpa, 2),
        "total_credits": total_credits,
        "generated_at": timezone.now()
    })

# --- Admin Views ---

@admin_required
def manage_students(request):
    students = Student.objects.all().select_related('user').order_by('-created_at')
    
    q = request.GET.get('q')
    if q:
        students = students.filter(
            Q(full_name__icontains=q) |
            Q(student_code__icontains=q) |
            Q(user__email__icontains=q) |
            Q(phone__icontains=q)
        )
    
    return render(request, "admin/manage_students.html", {"students": students, "search_query": q})

@admin_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('students:manage_students')
    else:
        form = StudentForm()
    
    return render(request, "admin/add_student.html", {"form": form})

@admin_required
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        form = StudentEditForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f"Student {student.full_name} updated successfully.")
            return redirect('students:manage_students')
    else:
        form = StudentEditForm(instance=student)
    
    return render(request, "admin/edit_student.html", {"form": form, "student": student})

@admin_required
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        user = student.user
        student.delete()
        user.delete() # Delete associated user
        messages.success(request, f"Student {student.full_name} deleted successfully.")
        return redirect('students:manage_students')
    
    return render(request, "admin/delete_student_confirm.html", {"student": student})