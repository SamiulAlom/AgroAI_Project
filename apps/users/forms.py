from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UserChangeForm
from .models import CustomUser


# ==========================================
# 1. LOGIN FORM (Frontend)
# ==========================================
class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Username (Mobile Number)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control rounded-pill px-4',
            'placeholder': '01xxxxxxxxx',
            'id': 'mobile_number',
        })
        self.fields['username'].label = "মোবাইল নম্বর"

        # Password
        self.fields['password'].widget.attrs.update({
            'class': 'form-control rounded-pill px-4',
            'placeholder': 'আপনার পাসওয়ার্ড দিন',
            'id': 'password',
        })
        self.fields['password'].label = "পাসওয়ার্ড"


# ==========================================
# 2. REGISTER FORM (Frontend)
# ==========================================
class UserRegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'mobile_number',
        ]

        labels = {
            'first_name': 'আপনার নাম (প্রথম অংশ)',
            'last_name': 'আপনার নাম (শেষ অংশ)',
            'email': 'ইমেইল',
            'mobile_number': 'মোবাইল নম্বর',
        }

        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control rounded-pill px-4',
                'placeholder': 'আপনার নাম লিখুন'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control rounded-pill px-4',
                'placeholder': 'নামের শেষ অংশ'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control rounded-pill px-4',
                'placeholder': 'example@gmail.com'
            }),
            'mobile_number': forms.TextInput(attrs={
                'class': 'form-control rounded-pill px-4',
                'placeholder': '01xxxxxxxxx'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Password styling for UserCreationForm
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({
                'class': 'form-control rounded-pill px-4',
                'placeholder': 'একটি শক্তিশালী পাসওয়ার্ড দিন'
            })
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({
                'class': 'form-control rounded-pill px-4',
                'placeholder': 'পুনরায় পাসওয়ার্ড লিখুন'
            })


# ==========================================
# 3. PROFILE UPDATE FORM (Frontend)
# ==========================================
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            'first_name', 
            'last_name', 
            'email', 
            'mobile_number', 
            'profile_picture'
        ]
        
        labels = {
            'first_name': 'নাম (প্রথম অংশ)',
            'last_name': 'নাম (শেষ অংশ)',
            'email': 'ইমেইল ঠিকানা',
            'mobile_number': 'মোবাইল নম্বর',
            'profile_picture': 'প্রোফাইল ছবি',
        }
        
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control rounded-pill px-4'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control rounded-pill px-4'}),
            'email': forms.EmailInput(attrs={'class': 'form-control rounded-pill px-4'}),
            'mobile_number': forms.TextInput(attrs={'class': 'form-control rounded-pill px-4'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control shadow-sm'}),
        }


# ==========================================
# 4. ADMIN PANEL FORMS (গুরুত্বপূর্ণ ফিক্স)
# ==========================================

# ✅ নতুন ইউজার তৈরির ফর্ম (Admin)
class CustomUserCreationForm(forms.ModelForm):
    # পাসওয়ার্ড ফিল্ডগুলো ম্যানুয়ালি তৈরি করা হচ্ছে যাতে অ্যাডমিন চিনতে পারে
    password = forms.CharField(label="Password", widget=forms.PasswordInput)
    confirm_password = forms.CharField(label="Confirm Password", widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ('mobile_number', 'first_name', 'last_name', 'email', 'is_staff', 'is_active')

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Password and Confirm Password do not match!")
        return cleaned_data

    def save(self, commit=True):
        # পাসওয়ার্ড হ্যাশ করে সেভ করা
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

# ✅ ইউজার এডিট করার ফর্ম (Admin)
class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = '__all__'