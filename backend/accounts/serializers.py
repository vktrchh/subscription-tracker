from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(
        max_length=254,
        error_messages={
            "invalid": "Некорректный адрес",
            "blank": "Некорректный адрес",
        },
    )
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )
    password_confirm = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(allow_blank=True)
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        allow_blank=True,
    )


class UserProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    base_currency = serializers.CharField()
    monthly_limit = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        allow_null=True,
    )