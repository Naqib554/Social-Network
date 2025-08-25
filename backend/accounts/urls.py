from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AllowAnyRegisterView, MeView, UserViewSet, FriendRequestViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(r"friend-requests", FriendRequestViewSet, basename="friend-request")

urlpatterns = [
    path("register/", AllowAnyRegisterView.as_view(), name="register"),
    path("me/", MeView.as_view(), name="me"),
    path("", include(router.urls)),
]
