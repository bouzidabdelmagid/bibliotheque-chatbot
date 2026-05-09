from django.urls import path
from . import views

urlpatterns = [
    # Routes spécifiques EN PREMIER (avant les routes avec paramètres)
    path('books/', views.get_all_books, name='get_all_books'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/search/', views.search_books, name='search_books'),
    path('books/available/', views.get_available_books, name='available_books'),

    # Routes avec paramètres EN DERNIER
    path('books/<int:pk>/', views.get_book_by_id, name='get_book_by_id'),
    path('books/<int:pk>/update/', views.update_book, name='update_book'),
    path('books/<int:pk>/delete/', views.delete_book, name='delete_book'),
    path('books/check/<str:titre>/', views.check_book_availability, name='check_availability'),
]