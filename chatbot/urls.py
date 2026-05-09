from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.chat, name='chat'),
    path('status/', views.chatbot_status, name='chatbot_status'),
]