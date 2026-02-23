from django.shortcuts import redirect
from functools import wraps
from .utils import get_role

def role_required(allowed_roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            role = get_role(request.user)

            if role not in allowed_roles:
                return redirect("no_permission")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")

        if not (request.user.is_superuser or request.user.is_staff):
            return redirect("no_permission")
        return view_func(request, *args, **kwargs)
    return wrapper


def teacher_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")

        role = get_role(request.user)
        if role != "teacher":
            return redirect("no_permission")

        return view_func(request, *args, **kwargs)
    return wrapper

def student_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")

        role = get_role(request.user)
        if role != "student":
            return redirect("no_permission")

        return view_func(request, *args, **kwargs)
    return wrapper

