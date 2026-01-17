import os
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import get_template
from django.contrib.staticfiles import finders
from decimal import Decimal

# ✅ Manual Font Registration Imports
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping # ✅ Fixed: Added missing import
from xhtml2pdf import pisa

from .models import Crop, AIModel, DetectionReport
from .services import analyze_crop_disease

# ==========================================
# HELPER: Link Callback (For Images Only)
# ==========================================
def link_callback(uri, rel):
    """
    Handles images by converting URLs to absolute system paths.
    Fonts are registered manually in Python, so this ignores them.
    """
    sUrl = settings.STATIC_URL
    mUrl = settings.MEDIA_URL
    mRoot = settings.MEDIA_ROOT
    sRoot = settings.STATIC_ROOT

    if uri.startswith(mUrl):
        path = os.path.join(mRoot, uri.replace(mUrl, ""))
    elif uri.startswith(sUrl):
        path = os.path.join(sRoot, uri.replace(sUrl, ""))
        if not os.path.exists(path):
            path = os.path.join(settings.BASE_DIR, 'static', uri.replace(sUrl, ""))
    else:
        return uri

    if not os.path.isfile(path):
        return None
    return path


# ==========================================
# 1. LISTING PAGE
# ==========================================
def detection_list(request):
    available_crops = Crop.objects.filter(aimodel__is_active=True).distinct()
    return render(request, 'smart_farming/detection_list.html', {'crops': available_crops})


# ==========================================
# 2. DETECTION PAGE (Includes Balance Logic)
# ==========================================
@login_required
def detect_crop_disease(request, crop_id):
    crop = get_object_or_404(Crop, id=crop_id)
    ai_model = AIModel.objects.filter(crop=crop, is_active=True).first()
    
    if not ai_model:
        messages.error(request, "দুঃখিত, এই ফসলের জন্য বর্তমানে কোনো মডেল সক্রিয় নেই।")
        return redirect('detection_list')

    # Cost per detection
    COST = Decimal('1.00')

    if request.method == 'POST':
        # 🔒 Server-side Security Check
        if request.user.current_balance < COST:
            messages.error(request, "আপনার পর্যাপ্ত ব্যালেন্স নেই। দয়া করে রিচার্জ করুন।")
            return redirect('detect_crop_disease', crop_id=crop.id)

        image_file = request.FILES.get('image')
        if not image_file:
            messages.error(request, "দয়া করে একটি ছবি আপলোড করুন।")
            return redirect('detect_crop_disease', crop_id=crop.id)

        try:
            # --- AI Call ---
            categories = ai_model.get_labels_list()
            ai_result = analyze_crop_disease(image_file, crop.name_en, categories)
            
            if not ai_result:
                raise Exception("AI did not return a valid response.")

            # --- Save Report ---
            report = DetectionReport.objects.create(
                user=request.user,
                model=ai_model,
                input_image=image_file,
                predicted_disease_en=ai_result.get('disease_en', 'Unknown'),
                predicted_disease_bn=ai_result.get('disease_bn', 'অজানা রোগ'),
                confidence_score=ai_result.get('confidence', 0.0),
                solution_text=ai_result.get('solution', 'পরামর্শ পাওয়া যায়নি।'),
                cost_deducted=COST
            )

            # --- Deduct Balance ---
            request.user.current_balance -= COST
            request.user.save()

            messages.success(request, "রোগ শনাক্তকরণ সফল হয়েছে!")
            return redirect('detection_result', report_id=report.id)

        except Exception as e:
            print(f"Error: {e}")
            messages.error(request, "দুঃখিত, সার্ভারে সমস্যা হয়েছে। আপনার ব্যালেন্স কাটা হয়নি।")

    return render(request, 'smart_farming/detect_image.html', {'crop': crop})


# ==========================================
# 3. RESULT PAGE
# ==========================================
@login_required
def detection_result(request, report_id):
    report = get_object_or_404(DetectionReport, id=report_id, user=request.user)
    return render(request, 'smart_farming/result.html', {'report': report})


# ==========================================
# 4. DOWNLOAD PDF (Robust Font Fix)
# ==========================================
@login_required
def download_report_pdf(request, report_id):
    report = get_object_or_404(DetectionReport, id=report_id, user=request.user)
    
    # ফন্ট পাথ (আপনার পিসির লোকেশন অনুযায়ী)
    font_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'Kalpurush.ttf')
    
    if os.path.exists(font_path):
        # ✅ ১. ফন্ট রেজিস্টার করা (নাম অবশ্যই 'Kalpurush' হতে হবে)
        pdfmetrics.registerFont(TTFont('Kalpurush', font_path))
        # ✅ ২. বোল্ড বা নরমাল টেক্সট সবকিছুর জন্য এই ফন্টকে ম্যাপ করা
        addMapping('Kalpurush', 0, 0, 'Kalpurush') # Normal
        addMapping('Kalpurush', 1, 0, 'Kalpurush') # Bold
    
    template_path = 'smart_farming/report_pdf.html'
    context = {'report': report, 'user': request.user}
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Report_{report.id}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    
    # ✅ ৩. এনকোডিং অবশ্যই utf-8 হতে হবে
    pisa_status = pisa.CreatePDF(html, dest=response, encoding='utf-8')
    
    return response
@login_required
def detection_history(request):
    # ইউজারের করা সব রিপোর্ট লেটেস্ট অনুযায়ী ফিল্টার করা
    reports = DetectionReport.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'smart_farming/history.html', {'reports': reports})