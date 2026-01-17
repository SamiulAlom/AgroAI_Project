import requests, json
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from .models import Transaction
from django.conf import settings
# আপনার লাইভ ক্রেডেনশিয়াল
PIPRAPAY_API_KEY = "11914968816956d68900d2f8411267663549807676956d68900d331480432780"
CREATE_CHARGE_URL = "https://dex-tradelab.com/api/create-charge"

@login_required
def add_money(request):
    if request.method == "POST":
        amount_raw = request.POST.get('amount')
        if not amount_raw or Decimal(amount_raw) < 10:
            messages.error(request, "ন্যূনতম ১০ টাকা প্রদান করুন।")
            return redirect('add_money')
            
        user = request.user
        amount = Decimal(amount_raw)

        # ট্রানজেকশন তৈরি
        txn = Transaction.objects.create(
            user=user, amount=amount, transaction_type='CREDIT',
            source='PIPRAPAY', status='PENDING'
        )

        payload = {
            "full_name": user.get_full_name() or str(user.mobile_number),
            "email_mobile": user.mobile_number,
            "amount": str(amount),
            "redirect_url": request.build_absolute_uri('/finance/payment-success/'),
            "cancel_url": request.build_absolute_uri('/finance/payment-cancel/'),
            "webhook_url": getattr(settings, "WEBHOOK_URL", ""),
            "return_type": "GET",
            "currency": "BDT",
            "metadata": {"transaction_id": txn.id}
        }
        
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "mh-piprapay-api-key": PIPRAPAY_API_KEY
        }

        try:
            response = requests.post(CREATE_CHARGE_URL, json=payload, headers=headers)
            res_data = response.json()
            
            if res_data.get('status') is True and 'pp_url' in res_data:
                return redirect(res_data['pp_url'])
            else:
                messages.error(request, "পেমেন্ট গেটওয়ে থেকে লিঙ্ক পাওয়া যায়নি।")
        except:
            messages.error(request, "সার্ভার এরর!")

    return render(request, 'finance/add_money.html')

@csrf_exempt
def piprapay_webhook(request):
    if request.method == 'POST':
        received_key = request.headers.get('mh-piprapay-api-key') or request.headers.get('Mh-Piprapay-Api-Key')
        if received_key != PIPRAPAY_API_KEY:
            return HttpResponse("Unauthorized", status=401)

        try:
            data = json.loads(request.body)
            status = str(data.get('status')).upper()
            
            if status == 'COMPLETED':
                txn_internal_id = data.get('metadata', {}).get('transaction_id')
                amount = Decimal(str(data.get('amount', 0)))

                txn = Transaction.objects.get(id=txn_internal_id, status='PENDING')
                user = txn.user
                
                user.current_balance += amount
                user.save()

                txn.status = 'COMPLETED'
                txn.gateway_txn_id = data.get('pp_id')
                txn.save()
                
                return JsonResponse({'status': True})
        except:
            pass
    return HttpResponse("OK", status=200)

@login_required
def payment_success(request):
    """ইউজার পেমেন্ট শেষে এই পেজে আসবে"""
    last_txn = Transaction.objects.filter(user=request.user).order_by('-created_at').first()
    return render(request, 'finance/payment_success.html', {'txn': last_txn})

@login_required
def payment_cancel(request):
    """পেমেন্ট বাতিল করলে ইউজার এখানে আসবে"""
    messages.warning(request, "পেমেন্ট বাতিল করা হয়েছে।")
    return redirect('user_dashboard')

@login_required
def transaction_history(request):
    """ইউজার তার সব লেনদেন এখানে দেখবে"""
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'finance/transactions.html', {'transactions': transactions})