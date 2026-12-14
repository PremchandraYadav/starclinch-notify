from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    return JsonResponse({"status": "ok", "service": "starclinch-notifications"})


def api_home(_request):
    """Root is API-only — point people at the Next.js app + useful endpoints."""
    return JsonResponse(
        {
            "service": "starclinch-notifications",
            "message": "This is the Django API. Open the frontend at http://localhost:3000",
            "health": "/api/health/",
            "auth": "/api/auth/login/",
            "notifications": "/api/notifications/triggers/",
            "django_admin": "/admin/",
        }
    )


urlpatterns = [
    path("", api_home),
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/auth/", include("accounts.urls")),
    path("api/notifications/", include("notifications.urls")),
]
