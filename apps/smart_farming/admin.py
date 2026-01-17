from django.contrib import admin
from django.db.models import Sum
from .models import Crop, AIModel, DetectionReport
from django import forms

# ✅ মডেল আপলোডের জন্য কাস্টম ফর্ম (ভ্যালিডেশনের জন্য)
class AIModelForm(forms.ModelForm):
    class Meta:
        model = AIModel
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        model_type = cleaned_data.get("model_type")
        model_file = cleaned_data.get("model_file")

        # লজিক: যদি FILE টাইপ হয়, তবে ফাইল আপলোড মাস্ট
        if model_type == 'FILE' and not model_file:
            if not self.instance.pk: # নতুন তৈরির সময়
                raise forms.ValidationError("You selected 'Custom Model File' but didn't upload any file!")
        
        return cleaned_data

@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    form = AIModelForm
    list_display = ('model_name', 'crop', 'model_type', 'is_active', 'total_usage', 'total_earnings')
    list_filter = ('model_type', 'is_active', 'crop')
    search_fields = ('model_name',)
    
    # 💰 ১. এই মডেল দিয়ে মোট ইনকাম
    def total_earnings(self, obj):
        earning = DetectionReport.objects.filter(model=obj).aggregate(Sum('cost_deducted'))['cost_deducted__sum']
        return f"৳ {earning}" if earning else "৳ 0.00"
    total_earnings.short_description = "Revenue Generated"
    
    # 📊 ২. মোট ব্যবহার
    def total_usage(self, obj):
        return DetectionReport.objects.filter(model=obj).count()

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ('name_en', 'name_bn', 'model_count')
    def model_count(self, obj):
        return obj.aimodel_set.count()

@admin.register(DetectionReport)
class DetectionReportAdmin(admin.ModelAdmin):
    list_display = ('user_mobile', 'model_name', 'disease', 'confidence', 'cost', 'created_at')
    list_filter = ('model__model_name', 'created_at')
    search_fields = ('user__mobile_number',)
    date_hierarchy = 'created_at' # তারিখ দিয়ে ফিল্টার
    
    def user_mobile(self, obj):
        return obj.user.mobile_number
    
    def model_name(self, obj):
        return obj.model.model_name if obj.model else "Deleted Model"
    
    def disease(self, obj):
        return obj.predicted_disease_en
    
    def confidence(self, obj):
        return f"{obj.confidence_score * 1:.1f}%"
    
    def cost(self, obj):
        return f"৳ {obj.cost_deducted}"