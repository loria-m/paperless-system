# dms/utils.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PyPDF2 import PdfReader, PdfWriter
import io
from django.conf import settings
import os

def apply_e_signature(document, user):
    input_path = document.file.path
    output_path = input_path.replace('.pdf', '_signed.pdf') if input_path.endswith('.pdf') else input_path + '_signed.pdf'
    
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica", 12)
    can.drawString(50, 50, f"Electronically Signed by {user.get_full_name() or user.username}")
    can.drawString(50, 35, f"Date: {timezone.now().strftime('%Y-%m-%d %H:%M')} | IP: 127.0.0.1")
    can.save()
    
    packet.seek(0)
    new_pdf = PdfReader(packet)
    existing_pdf = PdfReader(open(input_path, "rb"))
    output = PdfWriter()
    
    for i in range(len(existing_pdf.pages)):
        page = existing_pdf.pages[i]
        page.merge_page(new_pdf.pages[0])
        output.add_page(page)
    
    with open(output_path, "wb") as f:
        output.write(f)
    
    # Update file field
    document.file.name = output_path.replace(str(settings.MEDIA_ROOT) + '/', '')
    document.signed_by = user
    document.signed_at = timezone.now()
    document.status = 'e_signed'
    document.save()
    DocumentLog.objects.create(document=document, actor=user, action='E-Signed', notes='Digital signature applied')