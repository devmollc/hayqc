from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render


def staff_view(view):
    """Signed-in staff only. A signed-in non-staff user gets a 403 rather than a login loop."""

    @wraps(view)
    @login_required
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped


def render_or_partial(request, full_template, partial_template, context):
    template = partial_template if request.htmx else full_template
    return render(request, template, context)
