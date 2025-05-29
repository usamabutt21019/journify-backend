# journify_backend/diary/serializers.py

from rest_framework import serializers
from .models import DiaryEntry

class DiaryEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = DiaryEntry
        fields = '__all__'  # Or list fields explicitly
        read_only_fields = ['id', 'user', 'result']  # Let viewset handle these(remove it if user submits date)
