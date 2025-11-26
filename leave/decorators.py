from django.shortcuts import redirect
from functools import wraps
from django.core.exceptions import PermissionDenied


def group_required(group_names):
    """Checks if a user belongs to one of the required groups."""
    if not isinstance(group_names, list):
        group_names = [group_names]

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated:
                # Check for superuser access for admins (security backup)
                if 'Admins' in group_names and (request.user.is_superuser or request.user.is_staff):
                    return view_func(request, *args, **kwargs)

                # Check for standard group membership
                if request.user.groups.filter(name__in=group_names).exists():
                    return view_func(request, *args, **kwargs)

            # Redirect unauthorized users (e.g., non-admin trying to view manage page)
            raise PermissionDenied  # Django's built-in 403 response

        return wrapper

    return decorator