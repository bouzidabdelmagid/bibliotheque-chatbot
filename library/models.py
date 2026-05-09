from django.db import models


class Book(models.Model):

    class Categorie(models.TextChoices):
        ROMAN = 'roman', 'Roman'
        SCIENCE = 'science', 'Science'
        HISTOIRE = 'histoire', 'Histoire'
        INFORMATIQUE = 'informatique', 'Informatique'
        PHILOSOPHIE = 'philosophie', 'Philosophie'
        ART = 'art', 'Art'
        RELIGION = 'religion', 'Religion'
        AUTRE = 'autre', 'Autre'

    class Statut(models.TextChoices):
        DISPONIBLE = 'disponible', 'Disponible'
        EMPRUNTE = 'emprunté', 'Emprunté'
        RESERVE = 'réservé', 'Réservé'

    titre = models.CharField(max_length=255)
    auteur = models.CharField(max_length=255)
    categorie = models.CharField(
        max_length=20,
        choices=Categorie.choices,
        default=Categorie.AUTRE
    )
    annee_publication = models.IntegerField()
    quantite_disponible = models.IntegerField(default=1)
    statut = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.DISPONIBLE
    )
    description = models.TextField(blank=True, default='')
    cover_url = models.URLField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Livre'
        verbose_name_plural = 'Livres'

    def __str__(self):
        return f"{self.titre} — {self.auteur}"

    def save(self, *args, **kwargs):
        if self.quantite_disponible <= 0:
            self.statut = self.Statut.EMPRUNTE
        elif self.statut == self.Statut.EMPRUNTE and self.quantite_disponible > 0:
            self.statut = self.Statut.DISPONIBLE
        super().save(*args, **kwargs)