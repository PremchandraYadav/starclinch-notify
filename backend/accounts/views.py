import logging

from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Profile
from accounts.serializers import (
    LoginSerializer,
    PasswordResetRequestSerializer,
    PushSubscribeSerializer,
    RegisterSerializer,
    UserSerializer,
)
from notifications.services.dispatcher import fire_trigger

logger = logging.getLogger("accounts")
User = get_user_model()


def _tokens_for(user):
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


def _ensure_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        _ensure_profile(user).touch()
        return Response(
            {"user": UserSerializer(user).data, "tokens": _tokens_for(user)},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = authenticate(
            username=ser.validated_data["username"],
            password=ser.validated_data["password"],
        )
        if not user:
            return Response(
                {"detail": "Invalid username or password"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        profile = _ensure_profile(user)
        profile.touch()
        # this is the actual website trigger — login
        logs = fire_trigger("login", user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "tokens": _tokens_for(user),
                "notifications": [
                    {"channel": l.channel, "status": l.status} for l in logs
                ],
            }
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # fire before we care about token blacklist — JWT is stateless here
        logs = fire_trigger("logout", request.user)
        profile = _ensure_profile(request.user)
        profile.touch()
        # optional: blacklist refresh if client sends it
        refresh = request.data.get("refresh")
        if refresh:
            try:
                RefreshToken(refresh).blacklist()
            except Exception:
                # blacklist app not installed — fine for this assignment
                pass
        return Response(
            {
                "detail": "Logged out",
                "notifications": [
                    {"channel": l.channel, "status": l.status} for l in logs
                ],
            }
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _ensure_profile(request.user).touch()
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        user = request.user
        for field in ("first_name", "last_name", "email"):
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        profile = _ensure_profile(user)
        if "phone" in request.data:
            profile.phone = request.data["phone"]
            profile.save(update_fields=["phone"])
        return Response(UserSerializer(user).data)


class PushSubscribeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = PushSubscribeSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        profile = _ensure_profile(request.user)
        profile.onesignal_player_id = ser.validated_data["onesignal_player_id"]
        profile.save(update_fields=["onesignal_player_id"])
        return Response({"detail": "Web push subscribed", "player_id": profile.onesignal_player_id})


class PasswordResetRequestView(APIView):
    """Fires the password_reset trigger — no real email token flow needed for demo."""

    permission_classes = [AllowAny]

    def post(self, request):
        ser = PasswordResetRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        email = ser.validated_data["email"]
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            # don't leak whether the email exists
            return Response({"detail": "If that email exists, a reset notification was sent."})
        _ensure_profile(user)
        logs = fire_trigger("password_reset", user)
        return Response(
            {
                "detail": "If that email exists, a reset notification was sent.",
                "notifications": [
                    {"channel": l.channel, "status": l.status} for l in logs
                ],
            }
        )
