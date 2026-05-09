from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # API endpoints
    path('api/auth/', include('users.urls')),
    path('api/library/', include('library.urls')),
    path('api/chatbot/', include('chatbot.urls')),
    # Frontend views
    path('', include('web.urls')),
]