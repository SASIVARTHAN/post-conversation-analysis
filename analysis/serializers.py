from rest_framework import serializers
from .models import Conversation, Message, ConversationAnalysis


class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer for Message model.
    """
    class Meta:
        model = Message
        fields = ['id', 'sender', 'text', 'created_at']
        read_only_fields = ['id', 'created_at']


class ConversationSerializer(serializers.ModelSerializer):
    """
    Serializer for Conversation model with nested messages.
    """
    messages = MessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Conversation
        fields = ['id', 'title', 'created_at', 'messages']
        read_only_fields = ['id', 'created_at']


class ConversationCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a conversation from JSON upload.
    """
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    messages = serializers.ListField(
        child=serializers.DictField(),
        required=True
    )
    
    def validate_messages(self, value):
        """
        Validate that messages have required fields.
        """
        for msg in value:
            if 'sender' not in msg or 'text' not in msg:
                raise serializers.ValidationError(
                    "Each message must have 'sender' and 'text' fields."
                )
            if msg['sender'] not in ['user', 'ai']:
                raise serializers.ValidationError(
                    "Sender must be either 'user' or 'ai'."
                )
        return value
    
    def create(self, validated_data):
        """
        Create conversation and messages from validated data.
        """
        title = validated_data.get('title', 'Untitled Conversation')
        messages_data = validated_data['messages']
        
        conversation = Conversation.objects.create(title=title)
        
        for msg_data in messages_data:
            Message.objects.create(
                conversation=conversation,
                sender=msg_data['sender'],
                text=msg_data['text']
            )
        
        return conversation


class ConversationAnalysisSerializer(serializers.ModelSerializer):
    """
    Serializer for ConversationAnalysis model.
    """
    conversation = ConversationSerializer(read_only=True)
    conversation_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = ConversationAnalysis
        fields = [
            'id', 'conversation', 'conversation_id',
            'clarity_score', 'relevance_score', 'accuracy_score',
            'completeness_score', 'sentiment', 'empathy_score',
            'resolution', 'escalation_needed', 'fallback_frequency',
            'overall_score', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

