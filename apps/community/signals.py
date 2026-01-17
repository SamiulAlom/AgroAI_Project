from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Post, Comment, AbusiveLog
from .utils import analyze_bengali_text

@receiver(post_save, sender=Post)
@receiver(post_save, sender=Comment)
def auto_moderation_handler(sender, instance, created, **kwargs):
    if created:
        content_to_check = ""
        c_type = ""

        if isinstance(instance, Post):
            # টাইটেল এবং কন্টেন্ট একসাথে চেক করা হচ্ছে
            content_to_check = f"{instance.title} {instance.content}"
            c_type = "Post"
        elif isinstance(instance, Comment):
            content_to_check = instance.content
            # প্যারেন্ট থাকলে সেটি রিপ্লাই হিসেবে গণ্য হবে
            c_type = "Reply" if instance.parent else "Comment"

        # মডেল রান
        is_hate, score = analyze_bengali_text(content_to_check)

        if is_hate:
            # ডাটাবেসে লগ রাখা
            log = AbusiveLog.objects.create(
                user=instance.user,
                content=content_to_check,
                confidence=score * 100,
                content_type=c_type
            )

            # ৮০% কনফিডেন্স হলে অটো-ব্যান
            if score >= 0.80:
                user = instance.user
                user.is_ban = 1
                user.is_active = False
                user.save()
                
                log.is_auto_banned = True
                log.save()
                
                # কুরুচিপূর্ণ কন্টেন্টটি সাথে সাথে ডিলিট করা
                instance.delete()
                print(f"ACTION: User {user.mobile_number} BANNED for {c_type}")