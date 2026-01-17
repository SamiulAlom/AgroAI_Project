from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages

class BanCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # ডাটাবেস থেকে একদম লেটেস্ট ডাটা নিশ্চিত করা
            request.user.refresh_from_db()
            
            # Integer 1 কে শক্তভাবে চেক করা
            if int(getattr(request.user, 'is_ban', 0)) == 1:
                print(f"🚩 [Middleware] Banned User {request.user.mobile_number} detected! Kicking out...")
                logout(request)
                messages.error(request, "আপনার অ্যাকাউন্টটি ব্যান করা হয়েছে।")
                return redirect('login')
            
        response = self.get_response(request)
        return response