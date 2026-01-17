from django.db import models
from django.conf import settings

# ==========================================
# 1. POST MODEL
# ==========================================
class Post(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='forum_uploads/', blank=True, null=True)
    # লাইক সিস্টেমের জন্য
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='forum_likes', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return self.title

# ==========================================
# 2. COMMENT MODEL
# ==========================================
class Comment(models.Model):
    post = models.ForeignKey(Post, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    # রিপ্লাইয়ের জন্য সেলফ-রেফারেন্সিং ফিল্ড
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    # কমেন্টে আপভোটের জন্য
    upvotes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='comment_upvotes', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.parent:
            return f"Reply by {self.user.mobile_number} on Post #{self.post.id}"
        return f"Comment by {self.user.mobile_number} on {self.post.title}"

# ==========================================
# 3. ABUSIVE LOG MODEL (Fixed)
# ==========================================
class AbusiveLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    confidence = models.FloatField()
    content_type = models.CharField(max_length=20) # 'Post', 'Comment', or 'Reply'
    is_auto_banned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    
    def __str__(self):
        return f"Abuse ({self.content_type}): {self.user} - {self.confidence}%"