from django.contrib import admin
from django.db.models import Sum
from django.http import HttpResponse
from .models import Transaction, ModelRevenueAnalysis, DetectionIncomeLog
from apps.smart_farming.models import DetectionReport

# PDF Generation Imports
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

# ==========================================
# 1. TRANSACTION ADMIN (Wallet History)
# ==========================================
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user_mobile', 'amount', 'transaction_type', 'source', 'status', 'created_at')
    list_filter = ('status', 'transaction_type', 'source', 'created_at')
    search_fields = ('user__mobile_number', 'gateway_txn_id')
    date_hierarchy = 'created_at'
    
    actions = ['download_transaction_report']

    def user_mobile(self, obj):
        return obj.user.mobile_number

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        total_deposit = Transaction.objects.filter(
            transaction_type='CREDIT', 
            status='COMPLETED'
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        extra_context['title'] = f"Total System Deposit: ৳ {total_deposit}"
        return super().changelist_view(request, extra_context=extra_context)

    # 📥 Transaction PDF Logic (Fixed Overlap)
    @admin.action(description='📥 Download Transaction Report (PDF)')
    def download_transaction_report(self, request, queryset):
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="Transaction_Report.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom Style for Table Cell
        cell_style = ParagraphStyle(name='CellStyle', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER)

        elements.append(Paragraph("<b>AgroAI - Transaction History Report</b>", styles['Title']))
        elements.append(Spacer(1, 20))
        
        data = [['User', 'Type', 'Source', 'Date', 'Amount', 'Status']]
        total_amount = 0
        
        for txn in queryset:
            date = txn.created_at.strftime("%Y-%m-%d")
            # Wrapping text using Paragraph
            p_source = Paragraph(txn.source, cell_style)
            p_status = Paragraph(txn.status, cell_style)
            
            data.append([
                txn.user.mobile_number, 
                txn.transaction_type, 
                p_source, 
                date, 
                f"{txn.amount}", 
                p_status
            ])
            if txn.status == 'COMPLETED':
                total_amount += txn.amount

        data.append(['', '', '', 'TOTAL:', f"{total_amount}", ''])
        
        # ✅ Adjusted Widths (Total ~450-480 to fit page)
        table = Table(data, colWidths=[80, 60, 80, 75, 70, 75])
        
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), # Vertically center
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        
        elements.append(table)
        doc.build(elements)
        return response


# ==========================================
# 2. MODEL REVENUE ANALYTICS
# ==========================================
@admin.register(ModelRevenueAnalysis)
class ModelRevenueAdmin(admin.ModelAdmin):
    list_display = ('model_name', 'model_type', 'total_reports_generated', 'total_income_generated')
    list_filter = ('model_type', 'crop')
    search_fields = ('model_name',)
    
    actions = ['download_model_report']
    
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False
    def has_change_permission(self, request, obj=None): return False

    def total_reports_generated(self, obj):
        count = DetectionReport.objects.filter(model=obj).count()
        return f"{count} Reports"

    def total_income_generated(self, obj):
        earnings = DetectionReport.objects.filter(model=obj).aggregate(Sum('cost_deducted'))['cost_deducted__sum'] or 0
        return f"৳ {earnings}"

    # 📥 Model Revenue PDF Logic (Fixed Overlap)
    @admin.action(description='📥 Download Revenue Analytics (PDF)')
    def download_model_report(self, request, queryset):
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="Model_Revenue_Report.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        cell_style = ParagraphStyle(name='CellStyle', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER)
        
        elements.append(Paragraph("<b>AgroAI - AI Model Revenue Analytics</b>", styles['Title']))
        elements.append(Spacer(1, 20))
        
        data = [['Model Name', 'Type', 'Reports', 'Income (TK)']]
        grand_total = 0
        
        for model in queryset:
            count = DetectionReport.objects.filter(model=model).count()
            income = DetectionReport.objects.filter(model=model).aggregate(Sum('cost_deducted'))['cost_deducted__sum'] or 0
            grand_total += income
            
            # Use Paragraph for long model names
            p_name = Paragraph(model.model_name, cell_style)
            
            data.append([p_name, model.model_type, str(count), str(income)])
            
        data.append(['', '', 'TOTAL:', f"{grand_total}"])
        
        # ✅ Adjusted Widths
        table = Table(data, colWidths=[180, 90, 80, 100])
        
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.purple),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lavender),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        
        elements.append(table)
        doc.build(elements)
        return response


# ==========================================
# 3. DETECTION INCOME LOGS
# ==========================================
@admin.register(DetectionIncomeLog)
class DetectionIncomeLogAdmin(admin.ModelAdmin):
    list_display = ('user_mobile', 'model_used', 'disease_detected', 'income_from_user', 'created_at')
    list_filter = ('model__model_name', 'created_at')
    search_fields = ('user__mobile_number',)
    
    actions = ['download_detection_report']

    def has_add_permission(self, request): return False
    
    def user_mobile(self, obj): return obj.user.mobile_number
    def model_used(self, obj): return obj.model.model_name if obj.model else "Deleted Model"
    def disease_detected(self, obj): return obj.predicted_disease_en
    def income_from_user(self, obj): return f"৳ {obj.cost_deducted}"

    # 📥 Usage Report PDF Logic (Fixed Overlap)
    @admin.action(description='📥 Download Usage Report (PDF)')
    def download_detection_report(self, request, queryset):
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="Detection_Income_Report.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Left Align for disease names looks better
        cell_style = ParagraphStyle(name='CellStyle', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER)
        
        elements.append(Paragraph("<b>AgroAI - Detailed Usage Report</b>", styles['Title']))
        elements.append(Spacer(1, 20))

        data = [['User Mobile', 'Model', 'Disease Detected', 'Date', 'Fee']]
        total_income = 0

        for log in queryset:
            disease_text = log.predicted_disease_en
            date = log.created_at.strftime("%Y-%m-%d")
            total_income += log.cost_deducted
            
            # ✅ Paragraph for Wrapping Long Text
            p_model = Paragraph(log.model.model_name if log.model else "N/A", cell_style)
            p_disease = Paragraph(disease_text, cell_style)
            
            data.append([
                log.user.mobile_number, 
                p_model, 
                p_disease, 
                date, 
                str(log.cost_deducted)
            ])

        data.append(['', '', '', 'TOTAL:', f"{total_income}"])

        # ✅ Adjusted Widths (Total ~480)
        table = Table(data, colWidths=[85, 95, 130, 90, 60])
        
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        table.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))

        elements.append(table)
        doc.build(elements)
        return response