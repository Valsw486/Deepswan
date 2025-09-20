from django.contrib import admin
from .models import TelegramUser, UserMessage  # Добавляем импорт UserMessage

@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ['telegram_id', 'username', 'first_name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['telegram_id', 'username', 'first_name']

@admin.register(UserMessage)
class UserMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'text_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__first_name', 'text']

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Текст'