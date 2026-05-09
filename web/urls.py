from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login_view'),
    path('register/', views.register_view, name='register_view'),
    path('logout/', views.logout_view, name='logout_view'),

    # Library
    path('', views.books_list, name='books_list'),
    path('books/', views.books_list, name='books_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),

    # Chatbot
    path('chat/', views.chat_view, name='chat_view'),

    # Dashboard Admin
    path('dashboard/books/', views.dashboard_books, name='dashboard_books'),
    path('dashboard/users/', views.dashboard_users, name='dashboard_users'),
]