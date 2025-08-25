from django.db.models import Q
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model

from .models import Post, Comment, Like
from .serializers import PostSerializer, CommentSerializer
from .permissions import IsAuthorOrReadOnly

User = get_user_model()

def user_is_friend(u1, u2):
    if not (u1 and u2 and u1.is_authenticated and u2.is_authenticated):
        return False
    return u1.friends.filter(pk=u2.pk).exists()

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuthorOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        # Visible posts: your own + public + friends-only where you are a friend
        public_q = Q(visibility=Post.PUBLIC)
        own_q = Q(author=user)
        friends_q = Q(visibility=Post.FRIENDS, author__in=user.friends.all())
        return Post.objects.filter(public_q | own_q | friends_q).select_related("author").order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=["post"])
    def like(self, request, pk=None):
        post = self.get_object()
        Like.objects.get_or_create(post=post, user=request.user)
        return Response({"status": "liked"})

    @action(detail=True, methods=["post"])
    def unlike(self, request, pk=None):
        post = self.get_object()
        Like.objects.filter(post=post, user=request.user).delete()
        return Response({"status": "unliked"})

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Comment.objects.select_related("author", "post").all()
        post_id = self.request.query_params.get("post")
        if post_id:
            qs = qs.filter(post_id=post_id)
        return qs.order_by("created_at")

    def perform_create(self, serializer):
        # visibility check: cannot comment if you cannot see the post
        post = serializer.validated_data["post"]
        author = post.author
        if post.visibility == Post.PUBLIC or post.author_id == self.request.user.id or user_is_friend(author, self.request.user):
            serializer.save()
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You cannot comment on this post.")
