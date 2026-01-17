from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

# 1. Custom User Manager
class CustomUserManager(BaseUserManager):
    def create_user(self, mobile_number, email, password=None, **extra_fields):
        if not mobile_number:
            raise ValueError(_('The Mobile Number must be set'))
        if not email:
            raise ValueError(_('The Email must be set'))
            
        email = self.normalize_email(email)
        user = self.model(mobile_number=mobile_number, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, mobile_number, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        # সুপারইউজার সাধারণত ব্যানড হয় না, তাই ডিফল্ট ০
        extra_fields.setdefault('is_ban', 0) 

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(mobile_number, email, password, **extra_fields)

# 2. Custom User Model
class CustomUser(AbstractUser):
    username = None  
    email = models.EmailField(_('email address'), unique=True)
    mobile_number = models.CharField(max_length=15, unique=True, verbose_name=_('Mobile Number'))
    
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_verified = models.BooleanField(default=False)
    
    # ✅ নতুন কলাম: is_ban (0 = Active, 1 = Banned)
    is_ban = models.IntegerField(default=0, verbose_name=_('Ban Status'))
    
    objects = CustomUserManager()

    USERNAME_FIELD = 'mobile_number'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return self.mobile_number

# 3. OTP Model
class OTP(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_valid(self):
        return timezone.now() < self.expires_at

    def __str__(self):
        return f"OTP for {self.user.mobile_number}"