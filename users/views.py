from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .serializers import RegisterSerializer, UserSerializer, UpdateUserSerializer
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.conf import settings
from .tokens import password_reset_token

User = get_user_model()


def is_admin(user):
    return user.role == 'admin'


# ─── Auth ───────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Compte créé avec succès !',
            'user': UserSerializer(user).data,
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def logout(request):
    try:
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response(
            {'message': 'Déconnexion réussie !'},
            status=status.HTTP_200_OK
        )
    except Exception:
        return Response(
            {'error': 'Token invalide.'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


# ─── User Management (Admin only) ───────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_users(request):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    users = User.objects.all().order_by('-created_at')
    serializer = UserSerializer(users, many=True)
    return Response({
        'count': users.count(),
        'users': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_by_id(request, pk):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    try:
        user = User.objects.get(pk=pk)
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response(
            {'error': 'Utilisateur non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_user(request, pk):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    try:
        user = User.objects.get(pk=pk)
        serializer = UpdateUserSerializer(
            user, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Utilisateur mis à jour !',
                'user': UserSerializer(user).data
            })
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    except User.DoesNotExist:
        return Response(
            {'error': 'Utilisateur non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_user(request, pk):
    if not is_admin(request.user):
        return Response(
            {'error': 'Accès refusé. Admins seulement.'},
            status=status.HTTP_403_FORBIDDEN
        )
    try:
        user = User.objects.get(pk=pk)
        if user == request.user:
            return Response(
                {'error': 'Vous ne pouvez pas supprimer votre propre compte.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.delete()
        return Response(
            {'message': 'Utilisateur supprimé avec succès !'},
            status=status.HTTP_200_OK
        )
    except User.DoesNotExist:
        return Response(
            {'error': 'Utilisateur non trouvé.'},
            status=status.HTTP_404_NOT_FOUND
        )
    # ─── Password Reset ─────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):
    email = request.data.get('email')
    if not email:
        return Response(
            {'error': 'Email requis.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        user = User.objects.get(email=email)
        # Génère le token
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = password_reset_token.make_token(user)
        # Lien de reset
        reset_link = f"http://localhost:8000/api/auth/reset-password/{uid}/{token}/"
        # Envoie l'email
        send_mail(
            subject='Réinitialisation de votre mot de passe',
            message=f"""
Bonjour {user.full_name or user.username},

Vous avez demandé une réinitialisation de mot de passe.

Cliquez sur ce lien pour réinitialiser votre mot de passe :
{reset_link}

Ce lien est valable 24 heures.

Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.

Cordialement,
L'équipe Bibliothèque
            """,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return Response({
            'message': f'Email de réinitialisation envoyé à {email}',
            'debug_uid': uid,
            'debug_token': token
        })
    except User.DoesNotExist:
        return Response({
            'message': f'Email de réinitialisation envoyé à {email}'
        })


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request, uid, token):
    password = request.data.get('password')
    password2 = request.data.get('password2')

    if not password or not password2:
        return Response(
            {'error': 'Les deux mots de passe sont requis.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    if password != password2:
        return Response(
            {'error': 'Les mots de passe ne correspondent pas.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        uid_decoded = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=uid_decoded)

        if not password_reset_token.check_token(user, token):
            return Response(
                {'error': 'Token invalide ou expiré.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.set_password(password)
        user.save()
        return Response({
            'message': 'Mot de passe réinitialisé avec succès !'
        })
    except (User.DoesNotExist, ValueError):
        return Response(
            {'error': 'Lien invalide.'},
            status=status.HTTP_400_BAD_REQUEST
        )