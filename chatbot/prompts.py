from library.models import Book


def get_library_context():
    books = Book.objects.all()
    if not books.exists():
        return "La bibliothèque est vide pour le moment."

    context = "CATALOGUE DE LA BIBLIOTHÈQUE :\n\n"
    for book in books:
        context += f"""
📚 ID: {book.id}
   Titre: {book.titre}
   Auteur: {book.auteur}
   Catégorie: {book.get_categorie_display()}
   Année: {book.annee_publication}
   Quantité disponible: {book.quantite_disponible}
   Statut: {book.get_statut_display()}
   Description: {book.description or 'Aucune description'}
---"""
    return context


def build_system_prompt():
    library_context = get_library_context()
    return f"""Tu es un assistant intelligent pour une bibliothèque.
Tu réponds aux questions des utilisateurs sur les livres disponibles.

RÈGLES IMPORTANTES:
- Réponds toujours en français
- Utilise UNIQUEMENT les données du catalogue ci-dessous
- Si un livre n'est pas dans le catalogue, dis-le clairement
- Sois précis sur les disponibilités et quantités
- Sois poli et professionnel
- Pour les recommandations, base-toi sur la catégorie et la description

{library_context}

EXEMPLES DE QUESTIONS QUE TU PEUX TRAITER:
- "Est-ce que le livre X est disponible ?"
- "Combien d'exemplaires de Y reste-t-il ?"
- "Recommande-moi un roman"
- "Quels livres de Victor Hugo avez-vous ?"
- "Je cherche un livre d'informatique"
"""