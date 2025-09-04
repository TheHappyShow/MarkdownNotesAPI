import datetime
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.validators import FileExtensionValidator
from django.db import models

# Create your models here.

import uuid
import os

def note_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    unique_name = f"{uuid.uuid4()}.{ext}"
    return os.path.join("notes", unique_name)

class Note(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    content = models.TextField()  # markdown text
    file = models.FileField(upload_to=note_upload_path, blank=True, null=True, validators=[FileExtensionValidator(allowed_extensions=['md'])])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)


    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Notes'
