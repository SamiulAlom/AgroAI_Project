from django.urls import path
from . import views

urlpatterns = [
    path('add-money/', views.add_money, name='add_money'),
    path('webhook/', views.piprapay_webhook, name='piprapay_webhook'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-cancel/', views.payment_cancel, name='payment_cancel'),
    path('transactions/', views.transaction_history, name='transaction_history'), # নতুন পাথ
]