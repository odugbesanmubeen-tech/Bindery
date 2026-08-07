from django.contrib.auth.models import User
from django.db import models

from stories.models import Chapter, Story


class Comment(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} on {self.chapter}"


class Like(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("chapter", "user")


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("follower", "following")

    def __str__(self):
        return f"{self.follower.username} -> {self.following.username}"


class Library(models.Model):
    """A reader's bookshelf: stories they've bookmarked to keep reading."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="library")
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="libraries")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "story")
        ordering = ["-added_at"]
        verbose_name_plural = "library entries"
