"""
Cron job module for automatic analysis of new conversations.
"""
from django.utils import timezone
from .models import Conversation, ConversationAnalysis
from .analysis_service import analyze_conversation


def analyze_new_conversations():
    """
    Cron job function to automatically analyze any new conversations
    that haven't been analyzed yet.
    
    This function runs daily at 12 AM (configured in settings.py).
    """
    # Get all conversations that don't have an analysis yet
    conversations_without_analysis = Conversation.objects.filter(
        analysis__isnull=True
    )
    
    analyzed_count = 0
    errors = []
    
    for conversation in conversations_without_analysis:
        try:
            analyze_conversation(conversation.id)
            analyzed_count += 1
        except Exception as e:
            errors.append(f"Conversation {conversation.id}: {str(e)}")
    
    # Log results (in production, you might want to use proper logging)
    result = {
        'timestamp': timezone.now().isoformat(),
        'analyzed_count': analyzed_count,
        'errors': errors
    }
    
    print(f"Cron job completed: {result}")
    return result

