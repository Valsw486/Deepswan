from rest_framework import serializers
from .models import TelegramUser, UserMessage  # Добавляем импорт UserMessage


class TelegramUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramUser
        fields = ['telegram_id', 'username', 'first_name', 'last_name']

    def validate_telegram_id(self, value):
        if TelegramUser.objects.filter(telegram_id=value).exists():
            raise serializers.ValidationError("Пользователь с таким Telegram ID уже существует")
        return value


class UserMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserMessage
        fields = ['user', 'text', 'created_at']

