from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from apps.community.models import Post, Comment
# ✅ ফর্মগুলো ইমপোর্ট করা হলো
from .forms import CustomUserCreationForm, CustomUserChangeForm

# ==========================================
# 1. INLINES (User Profile এ পোস্ট ও কমেন্ট দেখার জন্য)
# ==========================================
class PostInline(admin.TabularInline):
    model = Post
    fields = ('content_snippet', 'created_at', 'likes_count')
    readonly_fields = ('content_snippet', 'created_at', 'likes_count')
    extra = 0 # এক্সট্রা খালি বক্স দেখাবে না
    can_delete = True
    show_change_link = True # এডিট পেজে যাওয়ার লিংক

    def content_snippet(self, obj):
        return obj.content[:50] + "..."
    
    def likes_count(self, obj):
        return obj.likes.count()

class CommentInline(admin.TabularInline):
    model = Comment
    fields = ('content_snippet', 'post_link', 'created_at')
    readonly_fields = ('content_snippet', 'post_link', 'created_at')
    extra = 0
    
    def content_snippet(self, obj):
        return obj.content[:50] + "..."
    
    def post_link(self, obj):
        return f"Post ID: {obj.post.id}"


# ==========================================
# 2. CUSTOM USER ADMIN CONFIGURATION
# ==========================================
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # ✅ ফর্ম কানেকশন
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    
    model = CustomUser
    ordering = ('mobile_number',)
    
    # তালিকায় কী কী কলাম দেখাবে
    list_display = ('mobile_number', 'full_name', 'user_groups', 'is_staff', 'is_active', 'is_ban')
    
    # ✅ ফিল্টার অপশন (is_ban যুক্ত করা হয়েছে)
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'is_ban', 'groups')
    
    # ইনলাইন যুক্ত করা হলো
    inlines = [PostInline, CommentInline]

    # ✅ ১. এডিট পেজের কনফিগারেশন (Update User)
    fieldsets = (
        ('Account Credentials', {'fields': ('mobile_number', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'profile_picture')}),
        ('Permissions & Roles', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Status', {'fields': ('is_ban', 'is_verified', 'current_balance')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    # ✅ ২. অ্যাড ইউজার পেজের কনফিগারেশন (Create User)
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'mobile_number', 'first_name', 'last_name', 'email', # বেসিক তথ্য
                'password', 'confirm_password', # ফর্ম থেকে আসা ফিল্ড
                'is_staff', 'is_active' # পারমিশন
            ),
        }),
    )

    # গ্রুপ নাম দেখানোর জন্য
    def user_groups(self, obj):
        return ", ".join([g.name for g in obj.groups.all()]) if obj.groups.exists() else "No Group"
    user_groups.short_description = "Role/Group"

    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"