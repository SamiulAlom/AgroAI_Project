from django.contrib import admin
from .models import ChatSession, ChatMessage

# ✅ ইনলাইন কনফিগারেশন: সেশনের ভেতরে মেসেজ দেখাবে
class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0 # এক্সট্রা খালি বক্স দেখাবে না
    readonly_fields = ('sender', 'text', 'timestamp') # হিস্ট্রি এডিট করা যাবে না, শুধু দেখা যাবে
    can_delete = False # চ্যাট ডিলিট করা বন্ধ (সিকিউরিটির জন্য)
    
    # মেসেজগুলো টাইম অনুযায়ী সাজানো থাকবে
    ordering = ('timestamp',)

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_mobile', 'started_at', 'total_messages')
    list_filter = ('started_at',)
    search_fields = ('user__mobile_number', 'messages__text') # মেসেজের টেক্সট দিয়েও সার্চ করা যাবে
    
    # সেশনের ভেতরে মেসেজ ইনলাইন হিসেবে যুক্ত করা হলো
    inlines = [ChatMessageInline]

    # ইউজারের মোবাইল নম্বর দেখানোর জন্য
    def user_mobile(self, obj):
        return obj.user.mobile_number
    user_mobile.short_description = "User Mobile"

    # মোট কতটি মেসেজ হয়েছে তা দেখানোর জন্য
    def total_messages(self, obj):
        return obj.messages.count()
    total_messages.short_description = "Message Count"

# আপনি চাইলে আলাদাভাবেও মেসেজ টেবিল দেখতে পারেন (Optional)
@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'sender', 'short_text', 'timestamp')
    list_filter = ('sender', 'timestamp')
    search_fields = ('text',)

    def session_id(self, obj):
        return f"Session #{obj.session.id}"
    
    def short_text(self, obj):
        return obj.text[:50] + "..."