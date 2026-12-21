from django.contrib import admin

from .models import SourceApplication


@admin.register(SourceApplication)
class SourceApplicationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "github_repo", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    readonly_fields = ("created_at", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
