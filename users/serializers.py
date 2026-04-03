from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'password', 'role']
        # role is optional during register, defaults to viewer
        extra_kwargs = {
            'role': {'required': False}
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'role', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']


class UpdateUserSerializer(serializers.ModelSerializer):
    """used by admin to update role or status of a user"""
    class Meta:
        model = User
        fields = ['name', 'role', 'status']
