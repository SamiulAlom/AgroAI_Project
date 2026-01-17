from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),   # Full Page: /chat/
    path('ask/', views.chat_api, name='chat_api'), # API: /chat/ask/
]