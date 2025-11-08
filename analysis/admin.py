from django.contrib import admin
from .models import Conversation, Message, ConversationAnalysis


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'sender', 'text_preview', 'created_at']
    list_filter = ['sender', 'created_at']
    search_fields = ['text']
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Text Preview'


@admin.register(ConversationAnalysis)
class ConversationAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'conversation', 'overall_score', 'sentiment',
        'resolution', 'escalation_needed', 'created_at'
    ]
    list_filter = ['sentiment', 'resolution', 'escalation_needed', 'created_at']
    readonly_fields = ['created_at']
