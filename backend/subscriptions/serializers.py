from rest_framework import serializers
from .models import Subscription, Category

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = '__all__'
        read_only_fields = ['owner']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['owner']


class SubscriptionCancelSerializer(serializers.Serializer):
    cancelled_on = serializers.DateField()

    category = serializers.IntegerField(
        source="category_id",
        required=False,
        allow_null=True,
    )