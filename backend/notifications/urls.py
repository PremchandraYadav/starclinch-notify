from django.urls import path

from notifications.views import (
    FireTriggerView,
    NotificationLogListView,
    TemplateDetailView,
    TemplateSyncView,
    TemplateTestSendView,
    TemplateToggleView,
    TriggerDetailView,
    TriggerListCreateView,
)

urlpatterns = [
    path("triggers/", TriggerListCreateView.as_view()),
    path("triggers/<int:pk>/", TriggerDetailView.as_view()),
    path("templates/<int:pk>/", TemplateDetailView.as_view()),
    path("templates/<int:pk>/toggle/", TemplateToggleView.as_view()),
    path("templates/<int:pk>/sync/", TemplateSyncView.as_view()),
    path("templates/<int:pk>/test/", TemplateTestSendView.as_view()),
    path("fire/<slug:slug>/", FireTriggerView.as_view()),
    path("logs/", NotificationLogListView.as_view()),
]
