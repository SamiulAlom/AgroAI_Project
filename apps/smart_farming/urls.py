from django.urls import path
from . import views

urlpatterns = [
    # ১. ফসলের তালিকা (যেখানে ইউজার ফসল নির্বাচন করবে)
    path('detect/', views.detection_list, name='detection_list'),
    
    # ২. ছবি আপলোড ও প্রসেসিং পেজ (Crop ID অনুযায়ী)
    path('detect/<int:crop_id>/', views.detect_crop_disease, name='detect_crop_disease'),
    
    # ৩. শনাক্তকরণের ইতিহাস (ইউজারের করা সব রিপোর্টের লিস্ট)
    # URL: /farming/results/
    path('results/', views.detection_history, name='detection_history'),
    
    # ৪. নির্দিষ্ট একটি রিপোর্টের রেজাল্ট দেখা
    path('result/<int:report_id>/', views.detection_result, name='detection_result'),
    
    # ৫. পিডিএফ ডাউনলোড
    path('report/pdf/<int:report_id>/', views.download_report_pdf, name='download_report_pdf'),
]