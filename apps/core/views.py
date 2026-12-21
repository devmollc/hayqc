from django.shortcuts import render

from .utils import staff_view


@staff_view
def help_page(request):
    return render(request, "core/help.html")
