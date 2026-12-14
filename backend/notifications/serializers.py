from rest_framework import serializers

from notifications.models import Channel, ChannelTemplate, NotificationLog, Trigger


class ChannelTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelTemplate
        fields = [
            "id",
            "channel",
            "title",
            "subject",
            "body",
            "provider_template_name",
            "provider_status",
            "is_enabled",
            "variable_map",
            "updated_at",
            "created_at",
        ]
        read_only_fields = ["id", "channel", "updated_at", "created_at"]


class TriggerListSerializer(serializers.ModelSerializer):
    """One admin-table row with nested cells for each channel."""

    templates = ChannelTemplateSerializer(many=True, read_only=True)
    whatsapp = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    webpush = serializers.SerializerMethodField()

    class Meta:
        model = Trigger
        fields = [
            "id",
            "slug",
            "name",
            "description",
            "is_active",
            "templates",
            "whatsapp",
            "email",
            "webpush",
            "updated_at",
        ]

    def _cell(self, obj, channel):
        for t in obj.templates.all():
            if t.channel == channel:
                return ChannelTemplateSerializer(t).data
        return None

    def get_whatsapp(self, obj):
        return self._cell(obj, Channel.WHATSAPP)

    def get_email(self, obj):
        return self._cell(obj, Channel.EMAIL)

    def get_webpush(self, obj):
        return self._cell(obj, Channel.WEBPUSH)


class TriggerWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trigger
        fields = ["slug", "name", "description", "is_active"]


class TemplateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelTemplate
        fields = [
            "title",
            "subject",
            "body",
            "provider_template_name",
            "provider_status",
            "is_enabled",
            "variable_map",
        ]


class TestSendSerializer(serializers.Serializer):
    recipient = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Optional override: phone / email / onesignal player id",
    )


class NotificationLogSerializer(serializers.ModelSerializer):
    trigger_slug = serializers.CharField(source="trigger.slug", read_only=True, default="")
    username = serializers.CharField(source="user.username", read_only=True, default="")

    class Meta:
        model = NotificationLog
        fields = [
            "id",
            "trigger_slug",
            "username",
            "channel",
            "status",
            "recipient",
            "payload",
            "response",
            "error",
            "created_at",
        ]
