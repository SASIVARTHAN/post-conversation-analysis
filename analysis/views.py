from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Conversation, ConversationAnalysis
from .serializers import (
    ConversationSerializer,
    ConversationCreateSerializer,
    ConversationAnalysisSerializer
)
from .analysis_service import analyze_conversation


@api_view(['POST'])
def upload_conversation(request):
    """
    POST /api/conversations/
    Upload a chat JSON and create a conversation with messages.
    
    Expected JSON format:
    {
        "title": "Optional conversation title",
        "messages": [
            {"sender": "user", "text": "Hello"},
            {"sender": "ai", "text": "Hi! How can I help?"},
            ...
        ]
    }
    """
    serializer = ConversationCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        conversation = serializer.save()
        response_serializer = ConversationSerializer(conversation)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def trigger_analysis(request):
    """
    POST /api/analyse/
    Trigger analysis for a conversation.
    
    Expected JSON format:
    {
        "conversation_id": 1
    }
    """
    conversation_id = request.data.get('conversation_id')
    
    if not conversation_id:
        return Response(
            {'error': 'conversation_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        conversation_id = int(conversation_id)
    except (ValueError, TypeError):
        return Response(
            {'error': 'conversation_id must be a valid integer'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        analysis = analyze_conversation(conversation_id)
        serializer = ConversationAnalysisSerializer(analysis)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Analysis failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_reports(request):
    """
    GET /api/reports/
    Get all analysis results.
    
    Optional query parameters:
    - conversation_id: Filter by specific conversation
    - sentiment: Filter by sentiment (positive/neutral/negative)
    - min_score: Minimum overall score
    """
    analyses = ConversationAnalysis.objects.all()
    
    # Filter by conversation_id if provided
    conversation_id = request.query_params.get('conversation_id')
    if conversation_id:
        try:
            analyses = analyses.filter(conversation_id=int(conversation_id))
        except ValueError:
            return Response(
                {'error': 'Invalid conversation_id'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Filter by sentiment if provided
    sentiment = request.query_params.get('sentiment')
    if sentiment:
        if sentiment not in ['positive', 'neutral', 'negative']:
            return Response(
                {'error': 'Invalid sentiment. Must be positive, neutral, or negative'},
                status=status.HTTP_400_BAD_REQUEST
            )
        analyses = analyses.filter(sentiment=sentiment)
    
    # Filter by minimum score if provided
    min_score = request.query_params.get('min_score')
    if min_score:
        try:
            analyses = analyses.filter(overall_score__gte=float(min_score))
        except ValueError:
            return Response(
                {'error': 'Invalid min_score'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    serializer = ConversationAnalysisSerializer(analyses, many=True)
    return Response({
        'count': len(serializer.data),
        'results': serializer.data
    }, status=status.HTTP_200_OK)
