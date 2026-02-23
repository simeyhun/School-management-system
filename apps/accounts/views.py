from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render,redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from apps.accounts.decorators import admin_required
from .utils import get_role
from apps.students.models import Student
from apps.teachers.models import Teacher
from apps.courses.models import Course, Enrollment
from apps.departments.models import Department
# Create your views here.
def index(request):
    if not request.user.is_authenticated:
        return redirect("login")

    role = get_role(request.user)

    if role == "admin":
        return redirect("admin_dashboard")
    elif role == "teacher":
        return redirect("teachers:teacher_dashboard")
    elif role == "student":
        return redirect("students:student_dashboard")

    return render(request, "accounts/no_role.html", {"msg": "Role not set for this account"})
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

           
            return HttpResponseRedirect(reverse("index"))

        else:
            return render(request, "accounts/login.html", {
                "message": "Invalid credentials."
            })

    return render(request, "accounts/login.html")
@admin_required
def admin_dashboard(request):
    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    total_departments = Department.objects.count()
    
    return render(request, "admin/dashboard.html", {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_departments": total_departments,
    })
def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))

def no_permission(request):
    return render(request, "accounts/no_permission.html")