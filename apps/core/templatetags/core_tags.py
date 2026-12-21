from datetime import datetime, timedelta

from django import template
from django.utils import timezone
from django.utils.html import urlize
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def agent_name(user):
    """Compact agent label: real name if we have one, else the email's local part."""
    if not user:
        return ""
    full_name = user.get_full_name() if hasattr(user, "get_full_name") else ""
    if full_name.strip():
        return full_name
    return (user.email or "").split("@")[0]


@register.filter
def urlize_blank(value):
    """Like urlize, but the links open in a new tab.

    Test cases are full of addresses to open. Following one in the same tab would take
    the tester off the board they are working from, losing a claim or half-typed notes.
    """
    # nofollow=False so urlize adds no rel of its own: both rels go in one attribute,
    # because a second rel on the same tag is invalid and browsers ignore it.
    linked = urlize(value or "", nofollow=False, autoescape=True)
    return mark_safe(linked.replace("<a href=", '<a target="_blank" rel="noopener nofollow" href='))


@register.filter
def time_since_short(value):
    """Compact age: 45s / 12m / 3h / 5d. Accepts a datetime or a timedelta."""
    if isinstance(value, datetime):
        value = timezone.now() - value
    if not isinstance(value, timedelta):
        return value
    if value.total_seconds() < 0:
        return "now"
    total_seconds = int(value.total_seconds())
    if total_seconds < 60:
        return f"{total_seconds}s"
    minutes = total_seconds // 60
    if minutes < 60:
        return f"{minutes}m"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h"
    days = hours // 24
    return f"{days}d"
