import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse # ✅ JsonResponse added
from django.db.models import Q
from django.utils.html import strip_tags
from django.conf import settings

from .models import Post, Comment, AbusiveLog
from apps.users.models import CustomUser
from .utils import analyze_bengali_text

# ==========================================
# 🛡️ INTERNAL HELPER: WARNING & BAN SYSTEM
# ==========================================
def internal_moderator(user, text, c_type, instance=None):
    is_hate, score = analyze_bengali_text(text)
    score_pct = score * 100

    if is_hate and score_pct >= 70: 
        
        previous_offenses = AbusiveLog.objects.filter(user=user).count()
        
        AbusiveLog.objects.create(
            user=user,
            content=text,
            content_type=c_type,
            confidence=score_pct,
            is_auto_banned=(previous_offenses >= 1)
        )

        if previous_offenses == 0:
            try: send_warning_email(user, text)
            except: pass
            
            if instance and instance.pk:
                instance.delete()
            
            return "WARNING"

        else:
            if not user.is_ban:
                user.is_ban = True
                user.is_active = True
                user.save()
                
                try: send_ban_email(user, text)
                except: pass
            
            if instance and instance.pk:
                instance.delete()
            
            return "BANNED"
            
    return False

# ==========================================
# 1. NEWSFEED & ADD POST
# ==========================================
@login_required
def forum_feed(request):
    search_query = request.GET.get('search', '')
    if search_query:
        posts = Post.objects.filter(
            Q(title__icontains=search_query) | Q(content__icontains=search_query)
        ).distinct().order_by('-created_at')
    else:
        posts = Post.objects.all().order_by('-created_at')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        full_text = f"{title} {content}"
        
        status = internal_moderator(request.user, full_text, "Post")
        
        if status == "BANNED":
            messages.error(request, 'বারবার অশালীন আচরণের কারণে আপনার অ্যাকাউন্টটি ব্যান করা হয়েছে।')
            return redirect('login')
        elif status == "WARNING":
            messages.warning(request, 'সতর্কবার্তা: আপনার পোস্টটি অশালীন হিসেবে চিহ্নিত হয়েছে এবং মুছে ফেলা হয়েছে। দ্বিতীয়বার এমন হলে ব্যান করা হবে।')
            return redirect('forum_feed')
            
        Post.objects.create(user=request.user, title=title, content=content, image=request.FILES.get('image'))
        messages.success(request, 'আপনার পোস্টটি সফলভাবে পাবলিশ হয়েছে!')
        return redirect('forum_feed')
            
    return render(request, 'community/feed.html', {'posts': posts, 'search_query': search_query})

@login_required
def add_post(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        full_text = f"{title} {content}"
        
        status = internal_moderator(request.user, full_text, "Post")
        
        if status == "BANNED":
            messages.error(request, 'অশালীন কন্টেন্টের জন্য আপনাকে ব্যান করা হয়েছে।')
            return redirect('login')
        elif status == "WARNING":
            messages.warning(request, 'সতর্কবার্তা: এটি আপনার প্রথম লঙ্ঘন। পরবর্তীবার ব্যান করা হবে।')
            return redirect('forum_feed')
            
        Post.objects.create(user=request.user, title=title, content=content, image=request.FILES.get('image'))
        messages.success(request, 'নতুন পোস্ট সফল হয়েছে!')
        return redirect('forum_feed')
    return render(request, 'community/add_post.html')

# ==========================================
# 2. POST DETAIL & COMMENTS
# ==========================================
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.filter(parent=None).order_by('-created_at')
    return render(request, 'community/post_detail.html', {'post': post, 'comments': comments})

@login_required
def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        content = request.POST.get('content')
        parent_id = request.POST.get('parent_id')
        parent_obj = Comment.objects.get(id=parent_id) if parent_id else None
        c_type = "Reply" if parent_obj else "Comment"

        status = internal_moderator(request.user, content, c_type)
        
        if status == "BANNED":
            messages.error(request, 'অশালীন মন্তব্যের কারণে আপনাকে ব্যান করা হয়েছে।')
            return redirect('login')
        elif status == "WARNING":
            messages.warning(request, 'সতর্কবার্তা: আপনার কমেন্টটি মুছে ফেলা হয়েছে। এটি একটি ওয়ার্নিং।')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', 'forum_feed'))
            
        Comment.objects.create(post=post, user=request.user, content=content, parent=parent_obj)
        messages.success(request, 'কমেন্ট সফল হয়েছে।')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', 'forum_feed'))

# ==========================================
# 3. EDIT & DELETE POST
# ==========================================
@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        
        status = internal_moderator(request.user, f"{title} {content}", "Post Edit", instance=post)
        
        if status == "BANNED":
            messages.error(request, 'আপনাকে ব্যান করা হয়েছে।')
            return redirect('login')
        elif status == "WARNING":
            messages.warning(request, 'সতর্কবার্তা: আপনার এডিট বাতিল করা হয়েছে।')
            return redirect('forum_feed')
            
        post.title = title
        post.content = content
        if request.FILES.get('image'):
            post.image = request.FILES.get('image')
        post.save()
        messages.success(request, 'আপনার পোস্টটি আপডেট করা হয়েছে!')
        return redirect('forum_feed')
    return render(request, 'community/edit_post.html', {'post': post})

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    post.delete()
    messages.success(request, 'পোস্টটি মুছে ফেলা হয়েছে।')
    return redirect('forum_feed')

# ==========================================
# 4. SYSTEM SCAN & ADMIN
# ==========================================
def run_full_scan(request):
    return JsonResponse({'status': 'success', 'message': 'Scan functionality disabled for safety in this version.'})

@login_required
def moderation_panel(request):
    logs = AbusiveLog.objects.all().order_by('-created_at')
    return render(request, 'community/moderation_panel.html', {'logs': logs})

@login_required
def manual_ban(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = True
    user.is_ban = True
    user.save()

    try: send_ban_email(user, "অ্যাডমিন কর্তৃক ম্যানুয়াল অ্যাকশন")
    except: pass

    messages.error(request, f"ইউজার {user} কে ম্যানুয়ালি ব্যান করা হয়েছে।")
    return redirect('moderation_panel')

@login_required
def my_posts(request):
    posts = Post.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'community/my_posts.html', {'posts': posts})

# ✅ FIX: AJAX Supported Like Logic
@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    liked = False
    
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    
    # Check if Request is AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked, 
            'total_likes': post.total_likes()
        })
        
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', 'forum_feed'))

@login_required
def upvote_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.upvotes.filter(id=request.user.id).exists():
        comment.upvotes.remove(request.user)
    else:
        comment.upvotes.add(request.user)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', 'forum_feed'))


# ==========================================
# 📧 EMAIL FUNCTIONS
# ==========================================

def send_warning_email(user, abusive_content):
    subject = "⚠️ সতর্কবার্তা: কমিউনিটি গাইডলাইন লঙ্ঘন - কৃষি-AI"
    from_email = settings.EMAIL_HOST_USER
    to_email = user.email

    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; border: 1px solid #ffc107; border-radius: 10px; padding: 20px;">
        <h2 style="color: #856404; text-align: center;">সতর্কবার্তা (Warning)</h2>
        <p>প্রিয় {user.first_name},</p>
        <p>আমরা লক্ষ্য করেছি যে আপনি কমিউনিটি গাইডলাইন লঙ্ঘন করে একটি মন্তব্য বা পোস্ট করেছেন।</p>
        
        <div style="background-color: #fff3cd; padding: 10px; border-left: 4px solid #ffc107; margin: 15px 0;">
            <strong>আপনার কন্টেন্ট:</strong> "{abusive_content}"
        </div>

        <p style="color: #dc3545;"><strong>সতর্কতা: এটি আপনার প্রথম লঙ্ঘন। পরবর্তীবার এমন হলে আপনার অ্যাকাউন্টটি স্থায়ীভাবে ব্যান করা হবে।</strong></p>
        
        <p>ধন্যবাদ,<br>কৃষি-AI টিম</p>
    </div>
    """
    _send_smtp_email(subject, html_content, to_email)


def send_ban_email(user, abusive_content):
    subject = "⛔ অ্যাকাউন্ট স্থগিতাদেশ - কৃষি-AI"
    from_email = settings.EMAIL_HOST_USER
    to_email = user.email

    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; border: 1px solid #dc3545; border-radius: 10px; padding: 20px;">
        <h2 style="color: #dc3545; text-align: center;">অ্যাকাউন্ট ব্যান করা হয়েছে</h2>
        <p>প্রিয় {user.first_name},</p>
        <p>পূর্বে সতর্ক করা সত্ত্বেও আপনি পুনরায় কমিউনিটি গাইডলাইন লঙ্ঘন করেছেন।</p>
        
        <div style="background-color: #f8d7da; padding: 10px; border-left: 4px solid #dc3545; margin: 15px 0;">
            <strong>সাম্প্রতিক কন্টেন্ট:</strong> "{abusive_content}"
        </div>

        <p>আমাদের নীতিমালা অনুযায়ী আপনার অ্যাকাউন্টটি <b>স্থায়ীভাবে ব্যান</b> করা হলো।</p>
        
        <p>ধন্যবাদ,<br>কৃষি-AI অ্যাডমিন প্যানেল</p>
    </div>
    """
    _send_smtp_email(subject, html_content, to_email)


def _send_smtp_email(subject, html_content, to_email):
    text_content = strip_tags(html_content)
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.EMAIL_HOST_USER
    msg["To"] = to_email
    msg.attach(MIMEText(text_content, "plain"))
    msg.attach(MIMEText(html_content, "html"))

    try:
        server = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=20)
        context = ssl._create_unverified_context()
        server.starttls(context=context)
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Email Error: {e}")
        return False