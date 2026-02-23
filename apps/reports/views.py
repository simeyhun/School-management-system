from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from apps.students.models import Student
from apps.teachers.models import Teacher
from apps.courses.models import Course
from .models import ReportRequest
from apps.accounts.decorators import admin_required
from django.contrib import messages
import csv
from django.utils import timezone

@admin_required
def report(request):
    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    total_courses = Course.objects.count()

    context = {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_courses": total_courses,
    }
    return render(request, "reports/report.html", context)

@admin_required
def export_students_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="student_report_{timezone.now().date()}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student Id', 'Full Name', 'Gender', 'Date of Birth', 'Phone', 'Address', 'Email'])

    students = Student.objects.all().select_related('user')
    for student in students:
        writer.writerow([
            student.student_code,
            student.full_name,
            student.gender,
            student.date_of_birth,
            student.phone,
            student.address,
            student.user.email
        ])

    return response

@admin_required
def export_students_pdf_view(request):
    students = Student.objects.all().select_related('user').order_by('student_code')
    return render(request, "reports/students_pdf_view.html", {
        "students": students,
        "generated_at": timezone.now()
    })

@admin_required
def admin_manage_report_requests(request):
    requests = ReportRequest.objects.all().order_by('-request_date')
    return render(request, "admin/manage_report_requests.html", {
        "report_requests": requests
    })

@admin_required
def admin_respond_report_request(request, request_id):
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
        
    return redirect("reports:admin_manage_report_requests")
