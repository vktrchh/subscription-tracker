from django.middleware.csrf import get_token

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import (
    LoginSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)
from accounts.services import get_account_service
from core.presentation.authentication import (
    CsrfRequiredAuthentication,
)


class CsrfView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        get_token(request._request)

        return Response(
            status=status.HTTP_204_NO_CONTENT,
            headers={"Cache-Control": "no-store"},
        )


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [CsrfRequiredAuthentication]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = get_account_service(
            request._request
        ).register(**serializer.validated_data)

        return Response(
            UserProfileSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [CsrfRequiredAuthentication]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = get_account_service(
            request._request
        ).authenticate(**serializer.validated_data)

        return Response(
            UserProfileSerializer(user).data,
            headers={"Cache-Control": "no-store"},
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        get_account_service(request._request).logout()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = get_account_service(
            request._request
        ).get_profile(request.user.id)

        return Response(
            UserProfileSerializer(user).data,
            headers={"Cache-Control": "no-store"},
        )