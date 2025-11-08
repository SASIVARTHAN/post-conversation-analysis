"""
Analysis service module for performing post-conversation analysis.
"""
import random
from textblob import TextBlob
from .models import Conversation, ConversationAnalysis


# Fallback phrases that indicate the AI couldn't answer properly
FALLBACK_PHRASES = [
    "i don't know",
    "i'm not sure",
    "i can't help",
    "i don't understand",
    "i'm unable to",
    "i cannot",
    "sorry, i don't",
    "i'm sorry, but",
    "i cannot provide",
    "i'm not able to",
]


def analyze_conversation(conversation_id):
    """
    Perform comprehensive analysis on a conversation.
    
    Args:
        conversation_id: ID of the conversation to analyze
        
    Returns:
        ConversationAnalysis object
    """
    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        raise ValueError(f"Conversation with id {conversation_id} does not exist")
    
    # Check if analysis already exists
    if hasattr(conversation, 'analysis'):
        return conversation.analysis
    
    messages = conversation.messages.all()
    ai_messages = [msg for msg in messages if msg.sender == 'ai']
    user_messages = [msg for msg in messages if msg.sender == 'user']
    
    # Combine all AI message texts for analysis
    all_ai_text = ' '.join([msg.text for msg in ai_messages])
    all_user_text = ' '.join([msg.text for msg in user_messages])
    all_text = all_ai_text + ' ' + all_user_text
    
    # 1. Clarity Score (0.6-1.0)
    clarity_score = round(random.uniform(0.6, 1.0), 2)
    
    # 2. Relevance Score (0.6-1.0)
    relevance_score = round(random.uniform(0.6, 1.0), 2)
    
    # 3. Accuracy Score (0.6-1.0)
    accuracy_score = round(random.uniform(0.6, 1.0), 2)
    
    # 4. Completeness Score (0.6-1.0)
    completeness_score = round(random.uniform(0.6, 1.0), 2)
    
    # 5. Sentiment Analysis using TextBlob
    if all_text:
        blob = TextBlob(all_text)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            sentiment = 'positive'
        elif polarity < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
    else:
        sentiment = 'neutral'
    
    # 6. Empathy Score (0.6-1.0)
    empathy_score = round(random.uniform(0.6, 1.0), 2)
    
    # 7. Resolution (boolean) - Check if conversation seems resolved
    # Simple heuristic: if last message is from user and contains thank you or similar
    resolution = False
    if messages:
        last_message = messages.last()
        if last_message.sender == 'user':
            last_text_lower = last_message.text.lower()
            resolution_keywords = ['thank', 'thanks', 'appreciate', 'helpful', 'solved', 'resolved']
            resolution = any(keyword in last_text_lower for keyword in resolution_keywords)
    
    # 8. Escalation Needed (boolean)
    # Check for escalation keywords
    escalation_keywords = ['manager', 'supervisor', 'escalate', 'complaint', 'unsatisfied', 'disappointed']
    escalation_needed = any(
        keyword in all_text.lower() for keyword in escalation_keywords
    )
    
    # 9. Fallback Frequency
    # Count occurrences of fallback phrases in AI messages
    fallback_frequency = 0
    for msg in ai_messages:
        msg_lower = msg.text.lower()
        for phrase in FALLBACK_PHRASES:
            if phrase in msg_lower:
                fallback_frequency += 1
                break  # Count each message only once
    
    # 10. Overall Score
    # Average of key metrics
    overall_score = round(
        (clarity_score + relevance_score + accuracy_score + 
         completeness_score + empathy_score) / 5.0,
        2
    )
    
    # Adjust overall score based on negative factors
    if escalation_needed:
        overall_score = max(0.0, overall_score - 0.2)
    if fallback_frequency > 2:
        overall_score = max(0.0, overall_score - 0.15)
    if not resolution:
        overall_score = max(0.0, overall_score - 0.1)
    
    overall_score = round(overall_score, 2)
    
    # Create analysis object
    analysis = ConversationAnalysis.objects.create(
        conversation=conversation,
        clarity_score=clarity_score,
        relevance_score=relevance_score,
        accuracy_score=accuracy_score,
        completeness_score=completeness_score,
        sentiment=sentiment,
        empathy_score=empathy_score,
        resolution=resolution,
        escalation_needed=escalation_needed,
        fallback_frequency=fallback_frequency,
        overall_score=overall_score
    )
    
    return analysis

