
from django.contrib import admin

from .models import Member, Event, Production


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = (
        "registrationnumber",
        "name",
        "course",
        "department",
        "date_joined",
    )
    search_fields = (
        "registrationnumber",
        "name",
        "course",
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "date",
        "location",
    )
    search_fields = ("title", "location")
    list_filter = ("date",)


@admin.register(Production)
class ProductionAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "production_date",
        "is_published",
        "updated_at",
    )
    list_filter = (
        "category",
        "is_published",
    )
    search_fields = ("title", "description")
    list_editable = ("is_published",)
