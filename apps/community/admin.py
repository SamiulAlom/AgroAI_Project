from django.contrib import admin
from django.utils.html import format_html
from .models import Post, Comment, AbusiveLog

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_mobile', 'title', 'content_snippet', 'likes_total', 'created_at')
    search_fields = ('title', 'content', 'user__mobile_number')
    list_filter = ('created_at',)
    
    def user_mobile(self, obj):
        return obj.user.mobile_number
    user_mobile.short_description = "User"

    def content_snippet(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content

    def likes_total(self, obj):
        return obj.likes.count()

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_mobile', 'post_title', 'content_snippet', 'created_at')
    search_fields = ('content', 'user__mobile_number', 'post__title')
    
    def user_mobile(self, obj):
        return obj.user.mobile_number
    
    def post_title(self, obj):
        return obj.post.title[:30] + "..."
    
    def content_snippet(self, obj):
        return obj.content[:50] + "..."

@admin.register(AbusiveLog)
class AbusiveLogAdmin(admin.ModelAdmin):
    # ✅ ডিসপ্লেতে 'user_status' যুক্ত করা হলো দেখার জন্য ইউজার ব্যান আছে কিনা
    list_display = ('user_mobile', 'content_type', 'confidence_score', 'user_status', 'is_auto_banned', 'created_at')
    list_filter = ('is_auto_banned', 'content_type', 'created_at')
    search_fields = ('content', 'user__mobile_number')
    readonly_fields = ('user', 'content', 'confidence', 'content_type', 'created_at')
    
    # ✅ কাস্টম অ্যাকশন যুক্ত করা হলো
    actions = ['ban_associated_users', 'unban_associated_users']

    def user_mobile(self, obj):
        return obj.user.mobile_number
    user_mobile.short_description = "User"

    def confidence_score(self, obj):
        return f"{obj.confidence}%"
    confidence_score.short_description = "Confidence"

    # ✅ ইউজার ব্যান কিনা তা আইকন দিয়ে দেখাবে
    def user_status(self, obj):
        if obj.user.is_ban:
            return format_html('<span style="color:red;">🚫 Banned</span>')
        return format_html('<span style="color:green;">✅ Active</span>')
    user_status.short_description = "Current Status"
    
    # ✅ অ্যাকশন ১: ইউজারকে ব্যান করা
    @admin.action(description='🚫 Ban selected users')
    def ban_associated_users(self, request, queryset):
        banned_count = 0
        for log in queryset:
            user = log.user
            if not user.is_ban:
                user.is_ban = True
                user.save()
                banned_count += 1
        self.message_user(request, f"Successfully banned {banned_count} users.")

    # ✅ অ্যাকশন ২: ভুল করে ব্যান হলে আনব্যান করা (Optional)
    @admin.action(description='✅ Unban selected users')
    def unban_associated_users(self, request, queryset):
        unbanned_count = 0
        for log in queryset:
            user = log.user
            if user.is_ban:
                user.is_ban = False
                user.save()
                unbanned_count += 1
        self.message_user(request, f"Successfully unbanned {unbanned_count} users.")

    # লগ ডিলিট পারমিশন বন্ধ (সিকিউরিটির জন্য)
    def has_add_permission(self, request):
        return False