def get_role(user):
    if user.is_superuser or user.is_staff:
        return "admin"

    if hasattr(user, "profile"):
        return user.profile.role

    return "unknown"
