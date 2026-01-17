from django.urls import path
from . import views

urlpatterns = [
    # ১. নিউজফিড পেজ (সব পোস্ট একসাথে দেখার জন্য)
    path('', views.forum_feed, name='forum_feed'),
    
    # ২. আলাদা পোস্ট তৈরি করার পেজ
    path('post/add/', views.add_post, name='add_post'),
    
    # ৩. পোস্টের বিস্তারিত এবং কমেন্ট/রিপ্লাই দেখার পেজ
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    
    # ৪. পোস্ট এডিট এবং ডিলিট
    path('post/edit/<int:post_id>/', views.edit_post, name='edit_post'),
    path('post/delete/<int:post_id>/', views.delete_post, name='delete_post'),
    
    # ৫. লাইক সিস্টেম (পোস্টের জন্য)
    path('post/like/<int:post_id>/', views.like_post, name='like_post'),
    
    # ৬. কমেন্ট এবং রিপ্লাই সেভ করা (এটি parent_id হ্যান্ডেল করবে)
    path('post/comment/<int:post_id>/', views.add_comment, name='add_comment'),
    
    # ৭. কমেন্টে আপভোট দেওয়ার সিস্টেম
    path('comment/upvote/<int:comment_id>/', views.upvote_comment, name='upvote_comment'),
    path('my-posts/', views.my_posts, name='my_posts'),
    path('moderation/abusive-logs/', views.moderation_panel, name='moderation_panel'),
    path('moderation/ban-user/<int:user_id>/', views.manual_ban, name='manual_ban'),
    path('moderation/run-scan/', views.run_full_scan, name='run_full_scan'),
    
    
]