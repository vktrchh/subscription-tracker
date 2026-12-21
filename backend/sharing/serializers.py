from rest_framework import serializers


class InviteSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class SplitSerializer(serializers.Serializer):
    method = serializers.ChoiceField(
        choices=["equal", "shares", "percent", "exact"]
    )
    values = serializers.DictField(
        child=serializers.CharField(max_length=32),
        required=False,
        default=dict,
    )


class IdSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class MemberSerializer(serializers.Serializer):
    userId = serializers.IntegerField()
    name = serializers.CharField()
    email = serializers.CharField(allow_blank=True)
    isOwner = serializers.BooleanField()
    status = serializers.ChoiceField(
        choices=["pending", "accepted", "declined"]
    )
    splitValue = serializers.CharField(allow_null=True)
    share = serializers.CharField(allow_null=True)


class SharedSubscriptionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    category = serializers.CharField()
    price = serializers.CharField()
    currency = serializers.CharField()
    periodLabel = serializers.CharField()
    role = serializers.ChoiceField(choices=["owner", "member"])
    ownerName = serializers.CharField()
    splitMethod = serializers.ChoiceField(
        choices=["equal", "shares", "percent", "exact"]
    )
    members = MemberSerializer(many=True)


class InvitationSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    subscriptionName = serializers.CharField()
    ownerName = serializers.CharField()
    price = serializers.CharField()
    currency = serializers.CharField()
    periodLabel = serializers.CharField()


class AvailableSubscriptionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    category = serializers.CharField()
    price = serializers.CharField()
    currency = serializers.CharField()
    periodLabel = serializers.CharField()


class SharedDataSerializer(serializers.Serializer):
    currentUserId = serializers.IntegerField()
    subscriptions = SharedSubscriptionSerializer(many=True)
    invitations = InvitationSerializer(many=True)
    availableSubscriptions = AvailableSubscriptionSerializer(many=True)