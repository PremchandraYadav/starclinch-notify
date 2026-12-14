from django.contrib import admin

from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "last_seen_at", "onesignal_player_id")
    search_fields = ("user__username", "phone", "user__email")
