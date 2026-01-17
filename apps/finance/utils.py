import requests, json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from .models import Transaction

# আপনার লাইভ তথ্য
PIPRAPAY_API_KEY = "YOUR_LIVE_API_KEY"
CREATE_CHARGE_URL = "https://dex-tradelab.com/api/create-charge"

@login_required
def add_money(request):
    if request.method == "POST":
        amount_raw = request.POST.get('amount')
        if not amount_raw or Decimal(amount_raw) < 10:
            messages.error(request, "ন্যূনতম ১০ টাকা রিচার্জ করুন।")
            return redirect('add_money')
            
        user = request.user
        amount = Decimal(amount_raw)

        # ১. ইন্টারনাল ট্রানজেকশন তৈরি
        txn = Transaction.objects.create(
            user=user, amount=amount, transaction_type='CREDIT',
            source='PIPRAPAY', status='PENDING'
        )

        payload = {
            "full_name": user.get_full_name() or str(user.mobile_number),
            "email_mobile": user.email or str(user.mobile_number),
            "amount": str(amount),
            "redirect_url": request.build_absolute_uri('/finance/success/'),
            "return_type": "GET",
            "cancel_url": request.build_absolute_uri('/finance/cancel/'),
            "webhook_url": "https://yourdomain.com/finance/webhook/", # আপনার লাইভ সাইট লিঙ্ক
            "currency": "BDT",
            "metadata": {"transaction_id": txn.id}
        }
        
        headers = {"accept": "application/json", "content-type": "application/json", "mh-piprapay-api-key": PIPRAPAY_API_KEY}

        try:
            response = requests.post(CREATE_CHARGE_URL, json=payload, headers=headers)
            data = response.json()
            if data.get('status') == 'success' or 'url' in data:
                return redirect(data['url'])
            else:
                messages.error(request, "পেমেন্ট গেটওয়েতে সমস্যা।")
        except:
            messages.error(request, "কানেকশন এরর!")
            
    return render(request, 'finance/add_money.html')

@csrf_exempt
def piprapay_webhook(request):
    if request.method == 'POST':
        received_key = request.headers.get('mh-piprapay-api-key') or request.headers.get('Mh-Piprapay-Api-Key')
        if received_key != PIPRAPAY_API_KEY:
            return HttpResponse("Unauthorized", status=401)

        data = json.loads(request.body)
        if data.get('status') == 'COMPLETED':
            txn_id = data.get('metadata', {}).get('transaction_id')
            try:
                txn = Transaction.objects.get(id=txn_id, status='PENDING')
                user = txn.user
                user.current_balance += Decimal(data.get('amount'))
                user.save()
                txn.status = 'COMPLETED'
                txn.gateway_txn_id = data.get('pp_id')
                txn.save()
                return JsonResponse({'status': True})
            except: pass
    return HttpResponse("OK")

def payment_success(request):
    messages.success(request, "পেমেন্ট সফল হয়েছে!")
    return redirect('user_dashboard')

def payment_cancel(request):
    messages.warning(request, "পেমেন্ট বাতিল করা হয়েছে।")
    return redirect('user_dashboard')