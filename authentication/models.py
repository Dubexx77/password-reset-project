# Create your models here.
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class ResetToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=64, default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        # Checks if token was made less than 24 hours ago and hasn't been used yet
        time_elapsed = timezone.now() - self.created_at
        hours_elapsed = time_elapsed.total_seconds() / 3600
        return not self.is_used and hours_elapsed < 24