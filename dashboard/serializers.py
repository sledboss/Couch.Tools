# imports
from rest_framework import serializers

# models
from dashboard.models import Transcription


class TranscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transcription
        fields = "__all__"
