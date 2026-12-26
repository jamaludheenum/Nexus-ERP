from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Safely exposes staff profile fields as JSON without leaking passwords.
    """
    class Meta:
        model = User
        fields = ("id", "email", "username", "role", "phone_number")
        read_only_fields = ("id", "email", "role")