from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .forms import UserLoginForm 

urlpatterns = [
    # Registration & OTP
    path('register/', views.register, name='register'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    
    # Login (Uses Custom Form)
    path('login/', auth_views.LoginView.as_view(
        template_name='users/login.html',
        authentication_form=UserLoginForm, 
        redirect_authenticated_user=True
    ), name='login'),
    
    # Logout
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # ✅ NEW: User Dashboard
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-forgot-otp/', views.verify_forgot_otp, name='verify_forgot_otp'),
    path('reset-password/', views.reset_password, name='reset_password'),

    path('profile/settings/', views.profile_settings, name='profile_settings'),
]