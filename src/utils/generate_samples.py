import os
import random
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch

def create_invoice(filename, amount, vendor, date):
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(1*inch, 10.5*inch, "INVOICE")
    
    c.setFont("Helvetica", 12)
    c.drawString(1*inch, 9.8*inch, f"Vendor: {vendor}")
    c.drawString(1*inch, 9.6*inch, f"Date: {date}")
    c.drawString(1*inch, 9.4*inch, f"Invoice #: INV-{random.randint(1000, 9999)}")
    
    # Draw a line
    c.line(1*inch, 9.2*inch, 7.5*inch, 9.2*inch)
    
    # Table Header
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, 8.8*inch, "Description")
    c.drawString(5*inch, 8.8*inch, "Quantity")
    c.drawString(6.5*inch, 8.8*inch, "Price")
    
    # Item
    c.setFont("Helvetica", 12)
    c.drawString(1*inch, 8.5*inch, "Professional Consulting Services")
    c.drawString(5*inch, 8.5*inch, "1")
    c.drawString(6.5*inch, 8.5*inch, f"${amount}")
    
    # Total
    c.line(1*inch, 8.0*inch, 7.5*inch, 8.0*inch)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(5*inch, 7.7*inch, "Total Amount:")
    c.drawString(6.5*inch, 7.7*inch, f"${amount}")
    
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(1*inch, 1*inch, "Thank you for your business. Please pay within 30 days.")
    c.save()

def create_notice(filename, subject, body, date):
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(4.25*inch, 10*inch, "OFFICIAL NOTICE")
    
    c.setFont("Helvetica", 12)
    c.drawString(1*inch, 9*inch, f"Date: {date}")
    c.drawString(1*inch, 8.8*inch, f"Subject: {subject}")
    
    textobject = c.beginText(1*inch, 8*inch)
    textobject.setFont("Helvetica", 12)
    textobject.setLeading(14)
    for line in body.split('\n'):
        textobject.textLine(line)
    c.drawText(textobject)
    
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1*inch, 4*inch, "Administration Department")
    c.save()

def create_medical_report(filename, patient, diagnosis, date):
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Times-Bold", 22)
    c.drawCentredString(4.25*inch, 10.5*inch, "CITY MEDICAL CENTER")
    c.setFont("Times-Roman", 10)
    c.drawCentredString(4.25*inch, 10.3*inch, "123 Healthcare Way, Mediville, TX 75001")
    
    c.line(1*inch, 10*inch, 7.5*inch, 10*inch)
    
    c.setFont("Times-Bold", 14)
    c.drawString(1*inch, 9.5*inch, "Patient Diagnosis Report")
    
    c.setFont("Times-Roman", 12)
    c.drawString(1*inch, 9*inch, f"Patient Name: {patient}")
    c.drawString(1*inch, 8.7*inch, f"Date of Examination: {date}")
    
    c.setFont("Times-Bold", 12)
    c.drawString(1*inch, 8*inch, "Clinical Observations:")
    c.setFont("Times-Roman", 12)
    c.drawString(1*inch, 7.7*inch, diagnosis)
    
    c.drawString(1*inch, 7*inch, "Prescribed Medications: Ibuprofen 400mg, Amoxicillin 500mg.")
    
    c.setFont("Times-Italic", 10)
    c.drawString(1*inch, 2*inch, "Signed: Dr. Sarah Smith, MD")
    c.save()

if __name__ == "__main__":
    os.makedirs("data/samples", exist_ok=True)
    
    create_invoice("data/samples/sample_invoice.pdf", "1,250.00", "Acme Corp", "March 15, 2024")
    create_notice("data/samples/sample_notice.pdf", "Office Renovation", "The office will be undergoing renovations starting next Monday.\nPlease move all personal items to the storage room.\nExpect noise during business hours.", "Feb 10, 2024")
    create_medical_report("data/samples/sample_medical.pdf", "John Doe", "Mild respiratory infection and seasonal allergies.", "April 05, 2024")
    
    print("Samples generated in data/samples/")
