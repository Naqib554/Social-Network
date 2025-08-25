from rest_framework import serializers
from .models import Notification
from django.contrib.auth import get_user_model

User = get_user_model()

class ActorTinySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "avatar"]

class NotificationSerializer(serializers.ModelSerializer):
    actor = ActorTinySerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "actor", "type", "message", "data", "is_read", "created_at"]
        read_only_fields = ["actor", "type", "message", "data", "created_at"]
