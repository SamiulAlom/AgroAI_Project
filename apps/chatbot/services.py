import google.generativeai as genai
from django.conf import settings
from .models import ChatSession, ChatMessage

def ask_gemini_with_memory(user, user_text):
    """
    Handles chat logic using ChatSession and ChatMessage models.
    Updated Logic: Greets only when appropriate.
    """
    try:
        # 1. Configure API
        if not settings.GEMINI_API_KEY:
            return "সিস্টেম এরর: API কি (Key) পাওয়া যায়নি।"
            
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.5-flash-lite')

        # 2. Get or Create Session
        session = ChatSession.objects.filter(user=user).last()
        if not session:
            session = ChatSession.objects.create(user=user)

        # 3. Retrieve History (Last 10 messages)
        recent_msgs = ChatMessage.objects.filter(session=session).order_by('-timestamp')[:10]
        history_context = ""
        for msg in reversed(recent_msgs):
            role = "User" if msg.sender == 'USER' else "Bot"
            history_context += f"{role}: {msg.text}\n"

        # 4. UPDATED SYSTEM INSTRUCTION (স্মার্ট গ্রিটিং)
        SYSTEM_INSTRUCTION = (
            "You are 'Agri Bot', a professional agriculture expert in Bangladesh. "
            "Instructions: "
            "1. You speak Bengali (বাংলা). "
            "2. Only say 'Assalamu Alaikum' (আসসালামু আলাইকুম) if the user says 'Hi', 'Hello', 'Salam', or starts a new conversation. Do NOT repeat it in every response. "
            "3. Provide expert advice on crops, pests, and soil in Bangladesh. "
            "4. Be polite, concise, and professional."
        )

        # 5. Construct Final Prompt
        final_prompt = (
            f"{SYSTEM_INSTRUCTION}\n\n"
            f"--- Chat History ---\n{history_context}\n"
            f"--- New Message ---\n"
            f"User: {user_text}\n"
            f"Bot:"
        )

        # 6. Generate Response
        response = model.generate_content(final_prompt)
        ai_reply = response.text

        # 7. Save to Database
        ChatMessage.objects.create(session=session, sender='USER', text=user_text)
        ChatMessage.objects.create(session=session, sender='BOT', text=ai_reply)

        return ai_reply

    except Exception as e:
        print(f"Gemini Error: {e}")
        return "দুঃখিত, বর্তমানে সার্ভারে সমস্যা হচ্ছে। কিছুক্ষণ পর আবার চেষ্টা করুন।"