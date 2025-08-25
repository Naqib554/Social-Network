from django.db import models
from django.conf import settings

class Notification(models.Model):
    LIKE = "LIKE"
    COMMENT = "COMMENT"
    FRIEND_REQUEST = "FRIEND_REQUEST"
    FRIEND_ACCEPTED = "FRIEND_ACCEPTED"
    TYPES = [(LIKE, "Like"), (COMMENT, "Comment"), (FRIEND_REQUEST, "Friend Request"), (FRIEND_ACCEPTED, "Friend Accepted")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")  # receiver
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="actor_notifications")
    type = models.CharField(max_length=20, choices=TYPES)
    message = models.CharField(max_length=255)  # short text for quick UI
    data = models.JSONField(default=dict, blank=True)  # ids: post_id, comment_id, etc.
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} <- {self.type}"
