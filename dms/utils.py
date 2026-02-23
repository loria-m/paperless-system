# dms/utils.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from PyPDF2 import PdfReader, PdfWriter
import io
from django.utils import timezone
from django.conf import settings
import os

def apply_e_signature(document, user):
    """
    Applies a visible electronic signature stamp to the bottom of every page of a PDF document.
    Updates the document object with signature metadata.
    """
    if not document.file.name.lower().endswith('.pdf'):
        # For simplicity we only support PDF signing in this version
        # You can extend this later to convert images/docs → PDF first
        return False

    input_path = document.file.path
    # We create signed version next to original (you can change logic to replace or version it)
    base, ext = os.path.splitext(input_path)
    output_path = f"{base}_signed{ext}"

    try:
        # Create signature overlay (one page size)
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=letter)
        can.setFont("Helvetica-Bold", 11)

        # Signature text
        sig_text = f"Electronically signed by {user.get_full_name() or user.username}"
        date_text = f"Date: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"

        # Position near bottom left
        x = 0.75 * inch
        y = 0.5 * inch

        can.drawString(x, y, sig_text)
        can.drawString(x, y - 14, date_text)

        # Optional: small line or box
        can.setStrokeColorRGB(0.2, 0.2, 0.8)
        can.setLineWidth(1)
        can.rect(x - 10, y - 25, 300, 40, fill=0)

        can.save()
        packet.seek(0)

        # Read overlay PDF (single page)
        new_pdf = PdfReader(packet)

        # Read original document
        existing_pdf = PdfReader(open(input_path, "rb"))
        output = PdfWriter()

        # Apply signature to EVERY page
        for i in range(len(existing_pdf.pages)):
            page = existing_pdf.pages[i]
            # Merge signature on top (you can adjust coordinates if needed)
            page.merge_page(new_pdf.pages[0])
            output.add_page(page)

        # Save signed version
        with open(output_path, "wb") as output_file:
            output.write(output_file)

        # Update model
        # We keep original file and add _signed version
        relative_signed_path = output_path.replace(str(settings.MEDIA_ROOT) + os.sep, '', 1)
        document.file.name = relative_signed_path
        document.signed_by = user
        document.signed_at = timezone.now()
        document.status = 'e_signed'
        document.save()

        # Log action
        from .models import DocumentLog
        DocumentLog.objects.create(
            document=document,
            actor=user,
            action="E-Signed",
            notes="Visible electronic signature applied to all pages"
        )

        return True

    except Exception as e:
        # In production → log error properly
        print(f"Error applying e-signature: {e}")
        return False