# myapp/admin.py
from django.contrib import admin
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'text_preview', 'sentiment', 'created_at')
    list_filter = ('sentiment', 'created_at')
    search_fields = ('user__username', 'text')
    readonly_fields = ('created_at',)
    
    def text_preview(self, obj):
        """Показывать первые 50 символов текста"""
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    
    text_preview.short_description = 'Текст отзыва'
