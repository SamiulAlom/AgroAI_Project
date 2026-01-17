from django.db import models
from django.conf import settings
# Smart Farming এর মডেলগুলো ইমপোর্ট করা হচ্ছে প্রক্সি করার জন্য
from apps.smart_farming.models import AIModel, DetectionReport

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('CREDIT', 'Credit (Add Money)'),
        ('DEBIT', 'Debit (Spend Money)'),
    )
    SOURCES = (
        ('PIPRAPAY', 'PipraPay Gateway'),
        ('REGISTRATION_BONUS', 'Registration Bonus'),
        ('DISEASE_DETECTION_FEE', 'Disease Detection Fee'),
        ('ADMIN_ADJUSTMENT', 'Admin Adjustment'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    source = models.CharField(max_length=30, choices=SOURCES)
    gateway_txn_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='COMPLETED')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.amount} BDT ({self.transaction_type})"

# ✅ ১. মডেল এনালিটিক্স প্রক্সি (Model Revenue Analytics)
# এটি ডাটাবেসে নতুন টেবিল বানাবে না, শুধু অ্যাডমিনে রিপোর্ট দেখাবে
class ModelRevenueAnalysis(AIModel):
    class Meta:
        proxy = True 
        verbose_name = "Model Revenue Report"
        verbose_name_plural = "📊 Model Revenue Reports"

# ✅ ২. ডিটেকশন ইনকাম লগ প্রক্সি (Detection Income Logs)
class DetectionIncomeLog(DetectionReport):
    class Meta:
        proxy = True
        verbose_name = "Detection Income Log"
        verbose_name_plural = "💰 Detection Income Logs"