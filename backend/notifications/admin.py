from django.contrib import admin

from notifications.models import ChannelTemplate, NotificationLog, Trigger


class ChannelTemplateInline(admin.TabularInline):
    model = ChannelTemplate
    extra = 0


@admin.register(Trigger)
class TriggerAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ChannelTemplateInline]


@admin.register(ChannelTemplate)
class ChannelTemplateAdmin(admin.ModelAdmin):
    list_display = ("trigger", "channel", "is_enabled", "provider_status", "updated_at")
    list_filter = ("channel", "is_enabled")


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "channel", "status", "trigger", "user", "recipient")
    list_filter = ("channel", "status")
    readonly_fields = ("payload", "response", "error", "created_at")
