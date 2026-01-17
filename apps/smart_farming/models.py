from django.db import models
from django.conf import settings

# ==========================================
# 1. CROP MODEL
# ==========================================
class Crop(models.Model):
    name_bn = models.CharField(max_length=50, verbose_name="Name (Bengali)") # e.g. ধান
    name_en = models.CharField(max_length=50, verbose_name="Name (English)") # e.g. Rice
    icon = models.ImageField(upload_to='crops/', blank=True, null=True)

    def __str__(self):
        return f"{self.name_en} ({self.name_bn})"


# ==========================================
# 2. AI MODEL CONFIGURATION
# ==========================================
class AIModel(models.Model):
    # ✅ মডেল টাইপ চয়েস (Gemini নাকি নিজস্ব ফাইল)
    MODEL_TYPE_CHOICES = (
        ('FILE', 'Custom Model File (.h5/.tflite)'),
        ('GEMINI', 'Google Gemini API'),
    )

    # আগের 'name' এর বদলে 'model_name' ব্যবহার করা হয়েছে যাতে অ্যাডমিনের সাথে মিলে
    model_name = models.CharField(max_length=100, verbose_name="Model Name") 
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    
    # ✅ নতুন ফিল্ড: টাইপ সিলেক্ট করার জন্য
    model_type = models.CharField(
        max_length=20, 
        choices=MODEL_TYPE_CHOICES, 
        default='FILE',
        help_text="Select 'Custom Model' to upload a file, or 'Gemini' to use Google API."
    )

    # Model File (.h5, .keras, .pt) - শুধুমাত্র FILE টাইপের জন্য
    model_file = models.FileField(upload_to='models/', blank=True, null=True)
    
    # Disease Categories (Classes)
    class_labels = models.TextField(
        help_text="Enter class names separated by commas (e.g. 'Healthy, Late Blight'). Order must match training indices.",
        default="Healthy, Disease"
    )
    
    version = models.CharField(max_length=20, default="1.0")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_labels_list(self):
        """Helper to convert the text string into a Python list"""
        if self.class_labels:
            return [label.strip() for label in self.class_labels.split(',')]
        return []

    def __str__(self):
        return f"{self.model_name} ({self.crop.name_en})"


# ==========================================
# 3. DETECTION REPORT & INCOME LOG
# ==========================================
class DetectionReport(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    model = models.ForeignKey(AIModel, on_delete=models.SET_NULL, null=True)
    input_image = models.ImageField(upload_to='disease_images/')
    
    # AI Prediction Results
    predicted_disease_bn = models.CharField(max_length=100, verbose_name="Disease (Bengali)")
    predicted_disease_en = models.CharField(max_length=100, verbose_name="Disease (English)", blank=True, null=True)
    
    confidence_score = models.FloatField()
    solution_text = models.TextField(help_text="Suggested solution in Bengali")
    
    # ✅ Cost Tracking (Finance Report এর জন্য ডিজিট বাড়ানো হয়েছে)
    cost_deducted = models.DecimalField(max_digits=10, decimal_places=2, default=1.00)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report {self.id} - {self.user}"