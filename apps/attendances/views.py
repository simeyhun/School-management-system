from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import student_required, teacher_required, admin_required
from .models import AbsenceRequest, Attendance
from .forms import AbsenceRequestForm
from apps.students.models import Student
from apps.teachers.models import Teacher
from apps.courses.models import Course, Enrollment
from django.contrib import messages
from django.utils import timezone
import json
from django.core.serializers.json import DjangoJSONEncoder
from apps.courses.models import Course, Enrollment, CourseSchedule

def get_teacher(user):
    try:
        return Teacher.objects.get(user=user)
    except Teacher.DoesNotExist:
        return None

# --- Student Views ---

@student_required
def student_request_absence(request):
    student = Student.objects.get(user=request.user)
    
    # Pre-fetch schedules for the student's courses to show in UI
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    schedules_data = {}
    
    for enroll in enrollments:
        schedules = CourseSchedule.objects.filter(course=enroll.course)
        schedules_list = []
        for s in schedules:
            schedules_list.append({
                'day': s.get_day_of_week_display(),
                'day_index': s.day_of_week,
                'start': s.start_time.strftime('%I:%M %p'),
                'end': s.end_time.strftime('%I:%M %p')
            })
        schedules_data[enroll.id] = schedules_list

    if request.method == 'POST':
        form = AbsenceRequestForm(request.POST, student=student)
        if form.is_valid():
            absence_request = form.save(commit=False)
            # Verify the enrollment belongs to the student (double check)
            if absence_request.enrollment.student == student:
                absence_request.save()
                messages.success(request, "Absence request submitted successfully.")
                return redirect('attendances:student_absence_history')
            else:
                messages.error(request, "Invalid course selection.")
    else:
        form = AbsenceRequestForm(student=student)

    return render(request, "attendances/student_request.html", {
        "form": form,
        "schedules_json": json.dumps(schedules_data, cls=DjangoJSONEncoder)
    })

@student_required
def student_absence_history(request):
    student = Student.objects.get(user=request.user)
    requests = AbsenceRequest.objects.filter(enrollment__student=student).order_by('-created_at')
    return render(request, "attendances/student_history.html", {"requests": requests})

@student_required
def student_cancel_absence(request, request_id):
    student = Student.objects.get(user=request.user)
    absence_request = get_object_or_404(AbsenceRequest, id=request_id, enrollment__student=student)
    
    if request.method == "POST":
        if absence_request.status == 'pending':
            absence_request.delete()
            messages.success(request, "Absence request cancelled successfully.")
        else:
            messages.error(request, "Cannot cancel a request that is already processed.")
            
    return redirect("attendances:student_absence_history")

# --- Teacher Views ---

@teacher_required
def teacher_manage_absences(request):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    # Get requests for courses taught by this teacher
    requests = AbsenceRequest.objects.filter(enrollment__course__teacher=teacher).order_by('-created_at')
    return render(request, "attendances/teacher_manage.html", {"requests": requests})

@teacher_required
def teacher_process_absence(request, request_id):
    teacher = get_teacher(request.user)
    if not teacher:
        return render(request, "accounts/no_role.html", {"msg": "Teacher profile not found. Please contact administrator."})
    absence_request = get_object_or_404(AbsenceRequest, id=request_id, enrollment__course__teacher=teacher)
    
    if request.method == "POST":
        action = request.POST.get("action")
        remark = request.POST.get("remark", "")
        
        if action == "approve":
            absence_request.status = "approved"
            # Automatically create Attendance record as Excused
            Attendance.objects.update_or_create(
                enrollment=absence_request.enrollment,
                date=absence_request.date,
                defaults={'status': 'Excused'}
            )
            messages.success(request, "Request approved. Attendance marked as Excused.")
        elif action == "reject":
            absence_request.status = "rejected"
            messages.warning(request, "Request rejected.")
        elif action == "cancel":
            if absence_request.status == "approved":
                Attendance.objects.filter(
                    enrollment=absence_request.enrollment,
                    date=absence_request.date,
                    status='Excused'
                ).delete()
            absence_request.status = "pending"
            absence_request.response_remark = None
            absence_request.approver = None
            absence_request.save()
            messages.info(request, "Action cancelled and request reverted to pending.")
            return redirect(request.META.get('HTTP_REFERER', 'attendances:student_absence_history'))
        
        absence_request.response_remark = remark
        absence_request.approver = request.user
        absence_request.save()
        
    return redirect("attendances:teacher_manage_absences")

# --- Admin Views ---

@admin_required
def admin_manage_absences(request):
    requests = AbsenceRequest.objects.all().order_by('-created_at')
    return render(request, "attendances/admin_manage.html", {"requests": requests})

@admin_required
def admin_process_absence(request, request_id):
    absence_request = get_object_or_404(AbsenceRequest, id=request_id)
    
    if request.method == "POST":
        action = request.POST.get("action")
        remark = request.POST.get("remark", "")
        
        if action == "approve":
            absence_request.status = "approved"
            Attendance.objects.update_or_create(
                enrollment=absence_request.enrollment,
                date=absence_request.date,
                defaults={'status': 'Excused'}
            )
            messages.success(request, "Request approved. Attendance marked as Excused.")
        elif action == "reject":
            absence_request.status = "rejected"
            messages.warning(request, "Request rejected.")
        elif action == "cancel":
            if absence_request.status == "approved":
                Attendance.objects.filter(
                    enrollment=absence_request.enrollment,
                    date=absence_request.date,
                    status='Excused'
                ).delete()
            absence_request.status = "pending"
            absence_request.response_remark = None
            absence_request.approver = None
            absence_request.save()
            messages.info(request, "Action cancelled and request reverted to pending.")
            return redirect(request.META.get('HTTP_REFERER', 'attendances:student_absence_history'))
        
        absence_request.response_remark = remark
        absence_request.approver = request.user
        absence_request.save()
        
    return redirect("attendances:admin_manage_absences")