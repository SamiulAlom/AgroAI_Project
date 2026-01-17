import random
import requests
import urllib.parse
import ssl
import smtplib  
from email.message import EmailMessage 
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from .models import OTP

def generate_and_send_otp(user):
    """
    Generates OTP and sends it using RAW SMTP (bypassing Django's wrapper)
    to guarantee SSL success on Windows.
    """

    # -------------------------------
    # 1️⃣ Generate OTP & Save
    # -------------------------------
    otp_code = str(random.randint(100000, 999999))

    OTP.objects.filter(user=user).delete()
    OTP.objects.create(
        user=user,
        otp_code=otp_code,
        expires_at=timezone.now() + timedelta(minutes=5)
    )
    print("✅ OTP generated:", otp_code)

    # -------------------------------
    # 2️⃣ Send OTP via EMAIL (Raw SMTP Method)
    # -------------------------------
    email_sent = False

    try:
        # Prepare the message
        msg = EmailMessage()
        msg["From"] = settings.EMAIL_HOST_USER
        msg["To"] = user.email
        msg["Subject"] = "AgroAI Verification Code"
        msg.set_content(f"আপনার ভেরিফিকেশন কোড: {otp_code}\nএই কোডটি ৫ মিনিটের জন্য বৈধ।")

        # ⚙️ Connect using raw smtplib (Exactly like your working demo)
        server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=20)
        
        # 🔥 FIX: Create unverified context
        context = ssl._create_unverified_context()
        
        # Start TLS with the fix
        server.starttls(context=context)
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        server.send_message(msg)
        server.quit()

        email_sent = True
        print("✅ EMAIL SENT SUCCESSFULLY (Raw SMTP)")

    except Exception as e:
        print("❌ Email FAILED")
        print(f"Error: {e}")

    # -------------------------------
    # 3️⃣ Send OTP via SMS
    # -------------------------------
    phone = getattr(user, "mobile_number", None) or str(user.username)
    phone = phone.replace(" ", "").replace("-", "")
    if phone.startswith("01"):
        phone = "88" + phone

    sms_sent = False
    api_key = "YOUR_API_KEY"
    sender_id = "YOUR_SENDER_ID"
    sms_text = f"AgroAI Verification Code: {otp_code}"
    encoded_message = urllib.parse.quote(sms_text)
    
    sms_url = f"http://bulksmsbd.net/api/smsapi?api_key={api_key}&type=text&number={phone}&senderid={sender_id}&message={encoded_message}"

    try:
        response = requests.get(sms_url, timeout=15, verify=False)
        if response.status_code == 200:
            sms_sent = True
            print("✅ SMS SENT")
    except Exception as e:
        print("❌ SMS FAILED")
        print(e)

    # -------------------------------
    # 4️⃣ Final Status
    # -------------------------------
    return {
        "otp": otp_code,
        "email_sent": email_sent,
        "sms_sent": sms_sent,
    }