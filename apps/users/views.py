from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from decimal import Decimal
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .forms import UserProfileForm
from apps.finance.models import Transaction

# Models and Utils
from .forms import UserRegisterForm
from .models import CustomUser, OTP
from .utils import generate_and_send_otp

# Necessary Imports from other apps
from apps.smart_farming.models import Crop, DetectionReport
from apps.finance.models import Transaction

# Safe import for ForumPost
try:
    from apps.community.models import Post as ForumPost
except ImportError:
    ForumPost = None

# ==========================================
# 1. LOGIN VIEW (Authentication & Ban Logic)
# ==========================================
from django.contrib.auth import authenticate, login, logout
from django.db import transaction


from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages


# আপনার হোম ভিউ (যদি থেকে থাকে)
def home_view(request):
    return render(request, 'home.html')

def login_view(request):
    # ১. ইউজার আগে থেকে লগইন থাকলে তার লেটেস্ট স্ট্যাটাস চেক
    if request.user.is_authenticated:
        request.user.refresh_from_db()
        is_ban_status = int(getattr(request.user, 'is_ban', 0))
        
        print(f"--- Already Logged In Check ---")
        print(f"User: {request.user.mobile_number} | Is_Ban: {is_ban_status}")
        
        if is_ban_status == 1:
            print("🚩 Banned user detected in session. Force Logging out...")
            logout(request)
            messages.error(request, 'আপনার অ্যাকাউন্টটি ব্যান করা হয়েছে।')
            return redirect('login')
        return redirect('user_dashboard')

    if request.method == 'POST':
        mobile = request.POST.get('mobile_number')
        password = request.POST.get('password')
        next_url = request.GET.get('next')

        print(f"--- New Login Attempt ---")
        print(f"Mobile: {mobile} | Next Path: {next_url}")

        # ২. ইউজার অথেন্টিকেশন
        user = authenticate(request, mobile_number=mobile, password=password)
        
        if user is not None:
            # ডাটাবেস থেকে টাটকা ডাটা আনা
            user.refresh_from_db()
            
            # Integer মানটিকে সরাসরি ইন্ট-এ রূপান্তর করে চেক করা
            is_ban_val = int(getattr(user, 'is_ban', 0))
            
            print(f"DEBUG: Authenticated User: {user.mobile_number}")
            print(f"DEBUG: Final is_ban value for check: {is_ban_val}")
            
            # 🚫 ৩. ব্যান চেক লজিক
            if is_ban_val == 1:
                print(f"🚩 BANNED LOGIN BLOCKED: {mobile}")
                logout(request) 
                messages.error(request, 'আপনার অ্যাকাউন্টটি অশালীন আচরণের জন্য ব্যান করা হয়েছে।', extra_tags='danger banned-message')
                return render(request, 'users/login.html')

            # ✅ ৪. ভেরিফিকেশন চেক
            if not user.is_verified:
                print(f"⚠️ User not verified: {mobile}")
                # generate_and_send_otp(user) # আপনার ওটিপি ফাংশন কল করুন
                request.session['verification_user_id'] = user.id
                messages.warning(request, 'আপনার অ্যাকাউন্টটি ভেরিফাইড নয়।')
                return redirect('verify_otp')

            # ✅ ৫. সফল লগইন
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            print(f"✅ Login Successful for: {user.mobile_number}")
            
            # ৬. রিডাইরেক্ট হ্যান্ডলিং
            if next_url:
                print(f"➡️ Redirecting to Next URL: {next_url}")
                return redirect(next_url)
            
            return redirect('user_dashboard')
            
        else:
            print(f"❌ Authentication Failed for: {mobile}")
            messages.error(request, 'ভুল মোবাইল নম্বর বা পাসওয়ার্ড।')
            
    return render(request, 'users/login.html')

# ==========================================
# 2. REGISTRATION VIEW
# ==========================================
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True  
            user.is_verified = False 
            user.is_ban = 0 # ডিফল্ট একটিভ
            user.current_balance = 0.00
            user.save()
            
            if generate_and_send_otp(user):
                request.session['verification_user_id'] = user.id
                messages.success(request, 'আপনার ইমেইল ও ফোনে একটি ভেরিফিকেশন কোড পাঠানো হয়েছে।')
                return redirect('verify_otp')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

# ==========================================
# 3. OTP VERIFICATION VIEW
# ==========================================
def verify_otp(request):
    user_id = request.session.get('verification_user_id')
    if not user_id:
        return redirect('login')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp_input')
        try:
            user = CustomUser.objects.get(id=user_id)
            otp_record = OTP.objects.filter(user=user).last()
            
            if otp_record and otp_record.otp_code == entered_otp and otp_record.is_valid():
                user.is_verified = True
                
                # ৩ টাকা রেজিস্ট্রেশন বোনাস লজিক
                if user.current_balance == 0:
                    bonus = Decimal('3.00')
                    user.current_balance = bonus
                    Transaction.objects.create(
                        user=user, amount=bonus, transaction_type='CREDIT',
                        source='REGISTRATION_BONUS', status='COMPLETED'
                    )
                
                user.save()
                otp_record.delete()
                del request.session['verification_user_id']
                
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                messages.success(request, 'ভেরিফিকেশন সফল! ৩ টাকা বোনাস পেয়েছেন।')
                return redirect('user_dashboard')
            else:
                messages.error(request, 'ভুল অথবা মেয়াদোত্তীর্ণ কোড।')
        except CustomUser.DoesNotExist:
            return redirect('register')

    return render(request, 'users/verify_otp.html')

# ==========================================
# 4. USER DASHBOARD (Security Logic Included)
# ==========================================
@login_required
def user_dashboard(request):
    user = request.user
    
    # ইন-অ্যাপ ব্যান চেক
    if user.is_ban == 1 or not user.is_active:
        logout(request)
        messages.error(request, 'আপনার অ্যাকাউন্টটি ব্যান করা হয়েছে।', extra_tags='banned-message')
        return redirect('login')

    # ডেটা লোড
    crops = Crop.objects.filter(aimodel__is_active=True).distinct()
    total_detections = DetectionReport.objects.filter(user=user).count()
    recent_reports = DetectionReport.objects.filter(user=user).order_by('-created_at')[:5]
    
    # ফোরাম পোস্ট কাউন্ট (নিশ্চিত হোন ForumPost মডেলটি ইমপোর্ট করা আছে)
    try:
        from apps.community.models import ForumPost
        forum_posts = ForumPost.objects.filter(user=user).count()
    except ImportError:
        forum_posts = 0

    # ✅ নতুন: সাম্প্রতিক ৫টি লেনদেন লোড করা
    recent_transactions = Transaction.objects.filter(user=user).order_by('-created_at')[:5]

    context = {
        'user': user, 
        'crops': crops, 
        'total_detections': total_detections,
        'recent_reports': recent_reports, 
        'forum_posts': forum_posts,
        'transactions': recent_transactions,  # টেমপ্লেটে ব্যবহারের জন্য ডাটা
    }
    return render(request, 'users/dashboard.html', context)

# ==========================================
# 5. FORGOT PASSWORD SYSTEM
# ==========================================
def forgot_password(request):
    if request.method == 'POST':
        identifier = request.POST.get('identifier')
        user = CustomUser.objects.filter(email=identifier).first() or \
               CustomUser.objects.filter(mobile_number=identifier).first()
        
        if user:
            if user.is_ban == 1:
                messages.error(request, 'ব্যানড অ্যাকাউন্টের পাসওয়ার্ড পুনরুদ্ধার সম্ভব নয়।', extra_tags='banned-message')
                return redirect('login')
                
            generate_and_send_otp(user)
            request.session['forgot_pass_user_id'] = user.id
            messages.success(request, 'আপনার ইমেইল/ফোনে ভেরিফিকেশন কোড পাঠানো হয়েছে।')
            return redirect('verify_forgot_otp')
        else:
            messages.error(request, 'এই ইমেইল/ফোন  টি আমাদের সিস্টেমে নেই।')
            
    return render(request, 'users/forgot_password.html')

def verify_forgot_otp(request):
    user_id = request.session.get('forgot_pass_user_id')
    if not user_id: return redirect('forgot_password')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp_input')
        user = get_object_or_404(CustomUser, id=user_id)
        otp_record = OTP.objects.filter(user=user).last()

        if otp_record and otp_record.otp_code == entered_otp and otp_record.is_valid():
            request.session['otp_verified_for_pass'] = True
            otp_record.delete()
            return redirect('reset_password')
        else:
            messages.error(request, 'ভুল কোড।')

    return render(request, 'users/verify_forgot_otp.html')

def reset_password(request):
    if not request.session.get('otp_verified_for_pass'):
        return redirect('forgot_password')

    if request.method == 'POST':
        new_pass = request.POST.get('new_password')
        confirm_pass = request.POST.get('confirm_password')

        if new_pass == confirm_pass:
            user_id = request.session.get('forgot_pass_user_id')
            user = CustomUser.objects.get(id=user_id)
            user.password = make_password(new_pass)
            user.save()
            
            del request.session['forgot_pass_user_id']
            del request.session['otp_verified_for_pass']
            
            messages.success(request, 'পাসওয়ার্ড সফলভাবে পরিবর্তন হয়েছে। এখন লগইন করুন।')
            return redirect('login')
        else:
            messages.error(request, 'পাসওয়ার্ড দুটি মেলেনি।')

    return render(request, 'users/reset_password.html')

# ==========================================
# 6. HELPERS
# ==========================================
def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    return render(request, 'home.html')

@login_required
def profile_settings(request):
    user = request.user
    
    # ✅ সিকিউরিটি চেক: ইউজার ব্যানড কিনা
    if user.is_ban == 1:
        logout(request)
        messages.error(request, 'আপনার অ্যাকাউন্টটি ব্যান করা হয়েছে।', extra_tags='banned-message')
        return redirect('login')

    # ✅ ডিফল্টভাবে ফর্মগুলো ইনিশিয়েলাইজ করা (যাতে UnboundLocalError না আসে)
    form = UserProfileForm(instance=user)
    pw_form = PasswordChangeForm(user)

    if request.method == 'POST':
        # ১. প্রোফাইল তথ্য আপডেট (নাম, ইমেইল, মোবাইল, ছবি)
        if 'update_profile' in request.POST:
            form = UserProfileForm(request.POST, request.FILES, instance=user)
            if form.is_valid():
                form.save()
                messages.success(request, 'আপনার প্রোফাইল সফলভাবে আপডেট করা হয়েছে।')
                return redirect('profile_settings')
            else:
                messages.error(request, 'প্রোফাইল আপডেটে কিছু ভুল হয়েছে।')
        
        # ২. পাসওয়ার্ড পরিবর্তন
        elif 'change_password' in request.POST:
            pw_form = PasswordChangeForm(user, request.POST)
            if pw_form.is_valid():
                updated_user = pw_form.save()
                update_session_auth_hash(request, updated_user) # লগআউট হওয়া রোধ করতে
                messages.success(request, 'আপনার পাসওয়ার্ড সফলভাবে পরিবর্তন করা হয়েছে।')
                return redirect('profile_settings')
            else:
                messages.error(request, 'পাসওয়ার্ড পরিবর্তনে সমস্যা হয়েছে। সঠিক তথ্য দিন।')
    
    return render(request, 'users/profile.html', {
        'form': form,
        'pw_form': pw_form
    })