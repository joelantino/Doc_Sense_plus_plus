from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def create_pdf(filename, content):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica", 12)
    
    y = height - 50
    for line in content:
        c.drawString(50, y, line)
        y -= 25
    c.save()

os.makedirs("data/samples", exist_ok=True)

# 1. Late Payment Notice
notice_content = [
    "URGENT: FINAL NOTICE OF OVERDUE PAYMENT",
    "Date: 2026-02-01",
    "Account Number: 998877-44",
    "",
    "Dear Customer,",
    "Our records indicate that your account is past due in the amount of $450.00.",
    "ACTION REQUIRED: Payment must be received by 2026-02-15 to avoid service interruption.",
    "",
    "Please contact our billing department at 1-800-555-0199 immediately.",
    "",
    "Regards,",
    "Global Telcom Services"
]
create_pdf("data/samples/late_payment_notice.pdf", notice_content)

# 2. Discharge Summary
medical_content = [
    "HOSPITAL DISCHARGE SUMMARY",
    "Patient Name: John Doe",
    "DOB: 1985-05-12",
    "Admission Date: 2026-01-28",
    "Discharge Date: 2026-02-01",
    "",
    "Diagnosis: Acute bronchitis with mild respiratory distress.",
    "Vitals: BP 135/85, HR 78, Temp 98.6F.",
    "",
    "Medications: Albuterol inhaler every 6 hours as needed.",
    "Follow-up Date: 2026-02-10 with Dr. Smith.",
    "",
    "Provider: St. Jude Medical Center",
    "Signature: Dr. A. Smith, M.D."
]
create_pdf("data/samples/discharge_summary.pdf", medical_content)

# 3. Software Invoice
invoice_content = [
    "INVOICE #INV-2026-881",
    "Vendor: CloudSync Solutions Inc.",
    "Date: 2026-02-03",
    "Total Amount: $2,850.00",
    "",
    "Line Items:",
    "1. Enterprise License (Annual) - $2,500.00",
    "2. Priority Support Add-on      - $350.00",
    "",
    "Payment Terms: Net 30",
    "Tax ID: EIN-12-3456789",
    "",
    "Thank you for your business!"
]
create_pdf("data/samples/cloudsync_invoice.pdf", invoice_content)

print("✅ Generated 3 additional high-context samples in data/samples/")
