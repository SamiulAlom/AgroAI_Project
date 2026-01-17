from .models import ChatSession, ChatMessage

def chat_widget_context(request):
    """
    Makes chat history available to the floating widget on every page.
    """
    if request.user.is_authenticated:
        # Get the latest session
        session = ChatSession.objects.filter(user=request.user).last()
        if session:
            # Get last 10 messages for the widget
            widget_history = ChatMessage.objects.filter(session=session).order_by('timestamp')[:20]
            return {'widget_history': widget_history}
    
    return {'widget_history': []}