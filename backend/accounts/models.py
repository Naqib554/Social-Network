from django.db import models
from django.contrib.auth.models import AbstractUser

def avatar_upload_to(instance, filename):
    return f"avatars/{instance.username}/{filename}"

class User(AbstractUser):
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_to, blank=True, null=True)
    is_private = models.BooleanField(default=False)
    # accepted friendships (symmetrical)
    friends = models.ManyToManyField("self", symmetrical=True, blank=True)

    def __str__(self):
        return self.username


class FriendRequest(models.Model):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    STATUS_CHOICES = [(PENDING, "Pending"), (ACCEPTED, "Accepted"), (DECLINED, "Declined")]

    from_user = models.ForeignKey(User, related_name="sent_requests", on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name="received_requests", on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("from_user", "to_user")

    def accept(self):
        if self.status != self.ACCEPTED:
            self.status = self.ACCEPTED
            self.save(update_fields=["status", "updated_at"])
            self.from_user.friends.add(self.to_user)
            self.to_user.friends.add(self.from_user)

    def decline(self):
        if self.status == self.PENDING:
            self.status = self.DECLINED
            self.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return f"{self.from_user} → {self.to_user} ({self.status})"
