from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .services import get_chatbot_response
from django.conf import settings


@api_view(['POST'])
@permission_classes([AllowAny])
def chat(request):
    message = request.data.get('message', '').strip()

    if not message:
        return Response(
            {'error': 'Le message ne peut pas être vide.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if len(message) > 500:
        return Response(
            {'error': 'Le message est trop long (max 500 caractères).'},
            status=status.HTTP_400_BAD_REQUEST
        )

    result = get_chatbot_response(message)

    if result['success']:
        return Response({
            'message': message,
            'response': result['response'],
            'model': result['model']
        })
    else:
        return Response({
            'message': message,
            'response': result['response'],
            'error': result.get('error', 'Erreur inconnue')
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def chatbot_status(request):
    from library.models import Book
    books_count = Book.objects.count()
    available_count = Book.objects.filter(statut='disponible').count()

    return Response({
        'status': 'online',
        'model': settings.GEMINI_MODEL,
        'bibliotheque': {
            'total_livres': books_count,
            'livres_disponibles': available_count
        }
    })
