from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    statut_display = serializers.CharField(
        source='get_statut_display',
        read_only=True
    )
    categorie_display = serializers.CharField(
        source='get_categorie_display',
        read_only=True
    )
    est_disponible = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'titre', 'auteur', 'categorie',
            'categorie_display', 'annee_publication',
            'quantite_disponible', 'statut', 'statut_display',
            'est_disponible', 'description', 'cover_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_est_disponible(self, obj):
        return obj.quantite_disponible > 0

    def validate_annee_publication(self, value):
        if value < 1000 or value > 2026:
            raise serializers.ValidationError(
                "L'année doit être entre 1000 et 2026."
            )
        return value

    def validate_quantite_disponible(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "La quantité ne peut pas être négative."
            )
        return value


class BookAvailabilitySerializer(serializers.ModelSerializer):
    est_disponible = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'titre', 'auteur',
            'quantite_disponible', 'statut', 'est_disponible',
            'cover_url'
        ]

    def get_est_disponible(self, obj):
        return obj.quantite_disponible > 0