from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from notifications.models import Channel, ChannelTemplate, NotificationLog, Trigger
from notifications.serializers import (
    NotificationLogSerializer,
    TemplateUpdateSerializer,
    TestSendSerializer,
    TriggerListSerializer,
    TriggerWriteSerializer,
)
from notifications.services.dispatcher import fire_trigger, test_send


class TriggerListCreateView(APIView):
    """GET list for admin table / POST to add a new trigger row."""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        qs = Trigger.objects.prefetch_related("templates").all()
        return Response(TriggerListSerializer(qs, many=True).data)

    def post(self, request):
        ser = TriggerWriteSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        trigger = ser.save()
        # every new row gets empty cells for the three channels
        for ch in Channel.values:
            ChannelTemplate.objects.get_or_create(trigger=trigger, channel=ch)
        trigger = Trigger.objects.prefetch_related("templates").get(pk=trigger.pk)
        return Response(TriggerListSerializer(trigger).data, status=status.HTTP_201_CREATED)


class TriggerDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def patch(self, request, pk):
        trigger = get_object_or_404(Trigger, pk=pk)
        ser = TriggerWriteSerializer(trigger, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        trigger = Trigger.objects.prefetch_related("templates").get(pk=pk)
        return Response(TriggerListSerializer(trigger).data)


class TemplateDetailView(APIView):
    """Create/edit/toggle a single cell (channel template)."""

    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request, pk):
        tmpl = get_object_or_404(ChannelTemplate, pk=pk)
        from notifications.serializers import ChannelTemplateSerializer

        return Response(ChannelTemplateSerializer(tmpl).data)

    def patch(self, request, pk):
        tmpl = get_object_or_404(ChannelTemplate, pk=pk)
        ser = TemplateUpdateSerializer(tmpl, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        from notifications.serializers import ChannelTemplateSerializer

        return Response(ChannelTemplateSerializer(tmpl).data)


class TemplateToggleView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        tmpl = get_object_or_404(ChannelTemplate, pk=pk)
        tmpl.is_enabled = not tmpl.is_enabled
        tmpl.save(update_fields=["is_enabled", "updated_at"])
        from notifications.serializers import ChannelTemplateSerializer

        return Response(ChannelTemplateSerializer(tmpl).data)


class TemplateSyncView(APIView):
    """
    WhatsApp 'Sync until approved' stub.
    Real Meta template submission needs Business Manager; for sandbox we
    just flip draft → pending → approved so the admin UX matches the brief.
    """

    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        tmpl = get_object_or_404(ChannelTemplate, pk=pk)
        if tmpl.channel != Channel.WHATSAPP:
            return Response(
                {"detail": "Sync is only for WhatsApp templates"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        flow = {"draft": "pending", "pending": "approved", "approved": "approved"}
        tmpl.provider_status = flow.get(tmpl.provider_status, "pending")
        if not tmpl.provider_template_name and tmpl.provider_status != "draft":
            # invent a local name so the cell isn't empty
            tmpl.provider_template_name = f"{tmpl.trigger.slug}_{tmpl.channel}"
        tmpl.save(update_fields=["provider_status", "provider_template_name", "updated_at"])
        from notifications.serializers import ChannelTemplateSerializer

        return Response(ChannelTemplateSerializer(tmpl).data)


class TemplateTestSendView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        tmpl = get_object_or_404(ChannelTemplate, pk=pk)
        ser = TestSendSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        recipient = ser.validated_data.get("recipient", "")
        log = test_send(tmpl, request.user, override_recipient=recipient)
        return Response(NotificationLogSerializer(log).data)


class FireTriggerView(APIView):
    """
    Explicit fire endpoint — useful for demos / password-reset style events.
    Regular users can fire for themselves; admins can pass user_id.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        target = request.user
        user_id = request.data.get("user_id")
        if user_id and request.user.is_staff:
            target = get_object_or_404(User, pk=user_id)
        elif user_id and int(user_id) != request.user.pk:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        extra = request.data.get("context") or {}
        logs = fire_trigger(slug, target, extra_context=extra)
        return Response(
            {
                "trigger": slug,
                "results": NotificationLogSerializer(logs, many=True).data,
            }
        )


class NotificationLogListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        qs = NotificationLog.objects.select_related("trigger", "user")[:100]
        return Response(NotificationLogSerializer(qs, many=True).data)
