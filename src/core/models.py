from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    """User profile with raw password storage for demonstration"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nickname = models.CharField(max_length=100, default='')
    bio = models.TextField(blank=True)
    # Store raw password in plain text (for verifying password change)
    raw_password = models.CharField(max_length=100, default='', blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

class Friend(models.Model):
    """Friends relationship for XSS worm"""
    from_user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='friends_from')
    to_user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='friends_to')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['from_user', 'to_user']
    
    def __str__(self):
        return f"{self.from_user.user.username} -> {self.to_user.user.username}"