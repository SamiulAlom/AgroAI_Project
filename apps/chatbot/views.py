from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from .services import ask_gemini_with_memory
from .models import ChatSession, ChatMessage

# ==========================================
# 1. FULL PAGE VIEW
# ==========================================
@login_required
def chat_home(request):
    """Renders the full-screen chat page with history."""
    session = ChatSession.objects.filter(user=request.user).last()
    chat_history = []
    
    if session:
        chat_history = ChatMessage.objects.filter(session=session).order_by('timestamp')
        
    return render(request, 'chatbot/chat_page.html', {'chat_history': chat_history})

# ==========================================
# 2. API VIEW (For Widget & Page)
# ==========================================
@login_required
@csrf_exempt 
def chat_api(request):
    """Handles AJAX requests from both Widget and Full Page."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message')
            
            if not user_message:
                return JsonResponse({'error': 'No message provided'}, status=400)
            
            bot_reply = ask_gemini_with_memory(request.user, user_message)
            return JsonResponse({'response': bot_reply})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)