from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import FriendRequest

User = get_user_model()

class UserPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "bio", "avatar", "is_private"]

class UserMeSerializer(serializers.ModelSerializer):
    friends_count = serializers.IntegerField(source="friends.count", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "bio", "avatar", "is_private", "friends_count"
        ]
        read_only_fields = ["username", "email"]

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email"),
            password=validated_data["password"],
        )

class FriendRequestSerializer(serializers.ModelSerializer):
    from_user = UserPublicSerializer(read_only=True)
    to_user = UserPublicSerializer(read_only=True)
    to_user_id = serializers.PrimaryKeyRelatedField(
        source="to_user", queryset=User.objects.all(), write_only=True
    )

    class Meta:
        model = FriendRequest
        fields = ["id", "from_user", "to_user", "to_user_id", "status", "created_at", "updated_at"]
        read_only_fields = ["status", "created_at", "updated_at"]

    def validate(self, attrs):
        request = self.context["request"]
        to_user = attrs["to_user"]
        if request.user == to_user:
            raise serializers.ValidationError("You cannot send a friend request to yourself.")
        exists = FriendRequest.objects.filter(from_user=request.user, to_user=to_user, status=FriendRequest.PENDING).exists()
        if exists:
            raise serializers.ValidationError("Friend request already sent.")
        already_friends = request.user.friends.filter(pk=to_user.pk).exists()
        if already_friends:
            raise serializers.ValidationError("You are already friends.")
        return attrs

    def create(self, validated_data):
        validated_data["from_user"] = self.context["request"].user
        return super().create(validated_data)
