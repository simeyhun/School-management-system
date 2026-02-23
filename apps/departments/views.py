from django.shortcuts import render, redirect, get_object_or_404
from apps.accounts.decorators import admin_required
from .models import Department
from .forms import DepartmentForm
from django.contrib import messages

@admin_required
def manage_departments(request):
    departments = Department.objects.all().order_by('name')
    return render(request, "admin/manage_departments.html", {"departments": departments})

@admin_required
def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department created successfully.")
            return redirect('departments:manage_departments')
    else:
        form = DepartmentForm()
    return render(request, "admin/add_department.html", {"form": form})

@admin_required
def edit_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, f"Department {department.name} updated successfully.")
            return redirect('departments:manage_departments')
    else:
        form = DepartmentForm(instance=department)
    return render(request, "admin/edit_department.html", {"form": form, "department": department})

@admin_required
def delete_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    if request.method == 'POST':
        department.delete()
        messages.success(request, f"Department {department.name} deleted successfully.")
        return redirect('departments:manage_departments')
    return render(request, "admin/delete_department_confirm.html", {"department": department})