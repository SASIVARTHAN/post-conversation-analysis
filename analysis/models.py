from django.db import models
from django.utils import timezone


class Conversation(models.Model):
    """
    Model to store conversation metadata.
    """
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
    
    def __str__(self):
        return f"{self.title} ({self.id})"


class Message(models.Model):
    """
    Model to store individual messages in a conversation.
    """
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['created_at']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
    
    def __str__(self):
        return f"{self.sender}: {self.text[:50]}..."


class ConversationAnalysis(models.Model):
    """
    Model to store analysis results for conversations.
    """
    SENTIMENT_CHOICES = [
        ('positive', 'Positive'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative'),
    ]
    
    conversation = models.OneToOneField(
        Conversation,
        on_delete=models.CASCADE,
        related_name='analysis'
    )
    
    # Analysis parameters
    clarity_score = models.FloatField(default=0.0, help_text="Score from 0.0 to 1.0")
    relevance_score = models.FloatField(default=0.0, help_text="Score from 0.0 to 1.0")
    accuracy_score = models.FloatField(default=0.0, help_text="Score from 0.0 to 1.0")
    completeness_score = models.FloatField(default=0.0, help_text="Score from 0.0 to 1.0")
    sentiment = models.CharField(
        max_length=10,
        choices=SENTIMENT_CHOICES,
        default='neutral'
    )
    empathy_score = models.FloatField(default=0.0, help_text="Score from 0.0 to 1.0")
    resolution = models.BooleanField(default=False, help_text="Whether the conversation was resolved")
    escalation_needed = models.BooleanField(default=False, help_text="Whether escalation is needed")
    fallback_frequency = models.IntegerField(default=0, help_text="Number of fallback phrases detected")
    overall_score = models.FloatField(default=0.0, help_text="Overall score from 0.0 to 1.0")
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Conversation Analysis'
        verbose_name_plural = 'Conversation Analyses'
    
    def __str__(self):
        return f"Analysis for Conversation {self.conversation.id} - Score: {self.overall_score:.2f}"
