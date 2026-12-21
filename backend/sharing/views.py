from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.services import get_user_by_email
from subscriptions.services import get_subscription_service
from sharing.services import SharingService

from .serializers import (
    InviteSerializer,
    SplitSerializer,
    IdSerializer,
    SharedDataSerializer,
)


def get_owned_subscription(request, subscription_id):
    return get_subscription_service().get(
        owner_id=request.user.pk,
        subscription_id=subscription_id,
    )


@extend_schema(responses=SharedDataSerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def shared_list(request):
    data = SharingService.list_shared(request.user)
    return Response(SharedDataSerializer(data).data)


@extend_schema(request=None, responses=IdSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def make_shared(request, subscription_id):
    subscription = get_owned_subscription(
        request, subscription_id
    )

    subscription = SharingService.make_shared(
        subscription,
        request.user,
    )

    return Response({"id": subscription.pk})


@extend_schema(
    request=InviteSerializer,
    responses={201: IdSerializer},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def invite(request, subscription_id):
    subscription = get_owned_subscription(
        request, subscription_id
    )

    serializer = InviteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = get_user_by_email(
        serializer.validated_data["email"]
    )

    member = SharingService.invite(
        subscription,
        user,
        request.user,
    )

    return Response({"id": member.pk}, status=201)


@extend_schema(request=None, responses=IdSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def accept(request, invitation_id):
    member = SharingService.get_invitation(
        invitation_id, request.user.pk
    )

    member = SharingService.accept(member, request.user)

    return Response({"id": member.pk})


@extend_schema(request=None, responses=IdSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def decline(request, invitation_id):
    member = SharingService.get_invitation(
        invitation_id, request.user.pk
    )

    member = SharingService.decline(member, request.user)

    return Response({"id": member.pk})


@extend_schema(
    request=SplitSerializer,
    responses=IdSerializer,
)
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def set_split(request, subscription_id):
    subscription = get_owned_subscription(
        request, subscription_id
    )

    serializer = SplitSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    SharingService.set_split(
        subscription,
        serializer.validated_data["method"],
        serializer.validated_data["values"],
        request.user,
    )

    return Response({"id": subscription.pk})


@extend_schema(responses={204: None})
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def remove_member(request, subscription_id, user_id):
    get_owned_subscription(request, subscription_id)

    member = SharingService.get_member(
        subscription_id, user_id
    )

    SharingService.remove_member(member, request.user)

    return Response(status=204)


@extend_schema(request=None, responses={204: None})
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def leave(request, subscription_id):
    member = SharingService.get_member(
        subscription_id, request.user.pk
    )

    SharingService.leave(member, request.user)

    return Response(status=204)