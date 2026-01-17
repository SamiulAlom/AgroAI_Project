from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.users.views import home_view # Import home view

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # User & Auth URLs
    path('auth/', include('apps.users.urls')),
    
    # Chatbot URLs (THIS WAS MISSING)
    path('chat/', include('apps.chatbot.urls')), 

    path('farming/', include('apps.smart_farming.urls')),
    # Home Page
    path('', home_view, name='home'),
    path('community/', include('apps.community.urls')),
    path('finance/', include('apps.finance.urls')),
    
]

# Static & Media Files
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)