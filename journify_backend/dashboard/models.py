from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from django.db.models import JSONField

class DiaryEntry(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    content = models.TextField()
    date = models.DateField()
    result = models.JSONField(null=True, blank=True, default=None, editable=False)
    recommendation = models.JSONField(null=True, blank=True, default=None, editable=False)

    def __str__(self):
        return f"{self.title} by {self.user} on {self.date}"

