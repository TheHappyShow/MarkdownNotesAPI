from django.core.validators import FileExtensionValidator
from rest_framework import serializers
from .models import Note


class NoteCheckSerializer(serializers.Serializer):
    tool = serializers.ChoiceField(choices=[('ru', 'ru'), ('en', 'en')])


class NoteCRUDSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'title', 'content', 'created_at', 'updated_at']


class NoteUploadSerializer(serializers.Serializer):
    file = serializers.FileField(validators=[FileExtensionValidator(allowed_extensions=['md'])])
    title = serializers.CharField(max_length=100)

