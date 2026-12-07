from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Category
from .serializers import (
    SubscriptionSerializer,
    SubscriptionCancelSerializer,
    CategorySerializer,
)
from .permissions import IsOwner
from .services import get_category_service, get_subscription_service



class SubscriptionViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def list(self, request, *args, **kwargs):
        subscriptions = get_subscription_service().list(
            owner_id=request.user.pk,
        )

        page = self.paginate_queryset(subscriptions)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(subscriptions, many=True)
        return Response(serializer.data)

    def get_object(self):
        subscription = get_subscription_service().get(
            owner_id=self.request.user.pk,
            subscription_id=int(self.kwargs["pk"]),
        )

        self.check_object_permissions(self.request, subscription)
        return subscription

    def _get_service_data(self, serializer):
        data = dict(serializer.validated_data)

        if "category" in data:
            category = data.pop("category")
            data["category_id"] = category.pk if category else None

        return data

    def perform_create(self, serializer):
        subscription = get_subscription_service().create(
            owner_id=self.request.user.pk,
            data=self._get_service_data(serializer),
        )

        serializer.instance = subscription

    def perform_update(self, serializer):
        subscription = get_subscription_service().update(
            owner_id=self.request.user.pk,
            subscription_id=serializer.instance.pk,
            data=self._get_service_data(serializer),
        )

        serializer.instance = subscription

    def perform_destroy(self, instance):
        get_subscription_service().delete(
            owner_id=self.request.user.pk,
            subscription_id=instance.pk,
        )

    @action(detail=True, methods=["post"])
    def pause(self, request, pk=None):
        subscription = get_subscription_service().change_status(
            owner_id=request.user.pk,
            subscription_id=int(pk),
            status="приостановлена",
        )

        return Response(self.get_serializer(subscription).data)

    @action(detail=True, methods=["post"])
    def resume(self, request, pk=None):
        subscription = get_subscription_service().change_status(
            owner_id=request.user.pk,
            subscription_id=int(pk),
            status="активна",
        )

        return Response(self.get_serializer(subscription).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        cancel_serializer = SubscriptionCancelSerializer(
            data=request.data,
        )
        cancel_serializer.is_valid(raise_exception=True)

        subscription = get_subscription_service().cancel(
            owner_id=request.user.pk,
            subscription_id=int(pk),
            cancelled_on=cancel_serializer.validated_data["cancelled_on"],
        )

        return Response(self.get_serializer(subscription).data)




class CategoryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        categories = get_category_service().list(
            owner_id=request.user.pk,
        )

        page = self.paginate_queryset(categories)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        category = get_category_service().create(
            owner_id=self.request.user.pk,
            name=serializer.validated_data["name"],
        )

        serializer.instance = category
