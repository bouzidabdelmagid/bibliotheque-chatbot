from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from .models import Book
from .serializers import BookSerializer, BookAvailabilitySerializer


def is_admin(user):
    return user.role == 'admin'


# ─── CRUD ───────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def get_all_books(request):
    books = Book.objects.all()
    serializer = BookSerializer(books, many=True)
    return Response({
        'count': books.count(),
        'books': serializer.data
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def get_book_by_id(request, pk):
    try:
        book = Book.objects.get(pk=pk)
        serializer = BookSerializer(book)
        return Response(serializer.data)
    except Book.DoesNotExist:
        return Response(
            {'error': 'Livre non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_book(request):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer = BookSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({
            'message': 'Livre ajouté avec succès !',
            'book': serializer.data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_book(request, pk):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    try:
        book = Book.objects.get(pk=pk)
        serializer = BookSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Livre mis à jour avec succès !',
                'book': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Book.DoesNotExist:
        return Response(
            {'error': 'Livre non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_book(request, pk):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    try:
        book = Book.objects.get(pk=pk)
        titre = book.titre
        book.delete()
        return Response({
            'message': f'"{titre}" supprimé avec succès !'
        })
    except Book.DoesNotExist:
        return Response(
            {'error': 'Livre non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )


# ─── Search & Availability ──────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def search_books(request):
    query = request.GET.get('q', '')
    categorie = request.GET.get('categorie', '')
    statut = request.GET.get('statut', '')

    books = Book.objects.all()

    if query:
        books = books.filter(
            Q(titre__icontains=query) |
            Q(auteur__icontains=query) |
            Q(description__icontains=query)
        )
    if categorie:
        books = books.filter(categorie=categorie)
    if statut:
        books = books.filter(statut=statut)

    serializer = BookSerializer(books, many=True)
    return Response({
        'count': books.count(),
        'query': query,
        'books': serializer.data
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def get_available_books(request):
    books = Book.objects.filter(
        statut='disponible',
        quantite_disponible__gt=0
    )
    serializer = BookAvailabilitySerializer(books, many=True)
    return Response({
        'count': books.count(),
        'books': serializer.data
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def check_book_availability(request, titre):
    books = Book.objects.filter(titre__icontains=titre)
    if not books.exists():
        return Response({
            'found': False,
            'message': f'Aucun livre trouvé avec le titre "{titre}"'
        }, status=status.HTTP_404_NOT_FOUND)

    serializer = BookAvailabilitySerializer(books, many=True)
    return Response({
        'found': True,
        'count': books.count(),
        'books': serializer.data
    })
