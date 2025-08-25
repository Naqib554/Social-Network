from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter

from .models import FriendRequest
from .serializers import (
    RegisterSerializer, UserPublicSerializer, UserMeSerializer, FriendRequestSerializer
)

User = get_user_model()

class AllowAnyRegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserMeSerializer
    def get_object(self):
        return self.request.user

class UserViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserPublicSerializer
    filter_backends = [SearchFilter]
    search_fields = ["username", "first_name", "last_name"]

class FriendRequestViewSet(viewsets.ModelViewSet):
    """
    create: send request (body: { "to_user_id": <id> })
    list:   ?box=inbox|outbox|all (default: inbox)
    POST /friend-requests/{id}/accept/
    POST /friend-requests/{id}/decline/
    """
    serializer_class = FriendRequestSerializer

    def get_queryset(self):
        user = self.request.user
        box = self.request.query_params.get("box", "inbox")
        qs = FriendRequest.objects.all().select_related("from_user", "to_user")
        if box == "outbox":
            return qs.filter(from_user=user).order_by("-created_at")
        if box == "all":
            return qs.filter(from_user=user) | qs.filter(to_user=user)
        return qs.filter(to_user=user).order_by("-created_at")  # inbox

    def perform_create(self, serializer):
        serializer.save()  # from_user set in serializer.create()

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        fr = self.get_object()
        if fr.to_user != request.user:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        fr.accept()
        return Response({"status": "accepted"})

    @action(detail=True, methods=["post"])
    def decline(self, request, pk=None):
        fr = self.get_object()
        if fr.to_user != request.user:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        fr.decline()
        return Response({"status": "declined"})
