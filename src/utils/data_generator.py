import random
from fpdf import FPDF
import pandas as pd
import os
from datetime import datetime, timedelta

class InvoiceGenerator:
    def __init__(self, output_dir="data/custom_dataset"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.vendors = [
            "TechSolutions Inc.", "Global Logistics Ltd.", "Alpha Medical Supply",
            "City Services Corp.", "Green Energy Systems"
        ]
        
        self.items = [
            ("Server Maintenance", 500, 2000),
            ("Gauze Pads", 10, 50),
            ("Consultation Fee", 100, 300),
            ("Shipping Charges", 20, 100),
            ("Laptop Repair", 150, 400)
        ]

    def generate_random_date(self):
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2025, 12, 31)
        time_between_dates = end_date - start_date
        days_between_dates = time_between_dates.days
        random_number_of_days = random.randrange(days_between_dates)
        return (start_date + timedelta(days=random_number_of_days)).strftime("%Y-%m-%d")

    def create_invoice(self, invoice_id):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        vendor = random.choice(self.vendors)
        date = self.generate_random_date()
        total_amount = 0
        
        # Header
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="INVOICE", ln=True, align='C')
        pdf.ln(10)
        
        # Details
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=f"Vendor: {vendor}", ln=True, align='L')
        pdf.cell(200, 10, txt=f"Date: {date}", ln=True, align='L')
        pdf.cell(200, 10, txt=f"Invoice ID: INV-{invoice_id:05d}", ln=True, align='L')
        pdf.ln(10)
        
        # Table Header
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(100, 10, "Description", 1, 0, 'C', 1)
        pdf.cell(40, 10, "Quantity", 1, 0, 'C', 1)
        pdf.cell(50, 10, "Price", 1, 1, 'C', 1)
        
        # Items
        num_items = random.randint(1, 4)
        for _ in range(num_items):
            item_name, min_p, max_p = random.choice(self.items)
            price = random.randint(min_p, max_p)
            qty = random.randint(1, 5)
            total = price * qty
            total_amount += total
            
            pdf.cell(100, 10, item_name, 1)
            pdf.cell(40, 10, str(qty), 1)
            pdf.cell(50, 10, f"${price}.00", 1, 1)
            
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(140, 10, "Total Amount:", 0, 0, 'R')
        pdf.cell(50, 10, f"${total_amount}.00", 1, 1, 'C')
        
class NoticeGenerator:
    def __init__(self, output_dir="data/custom_dataset"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.subjects = ["Policy Update", "Maintenance Alert", "Holiday Schedule", "Safety Warning"]
        
    def create_notice(self, notice_id):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="OFFICIAL NOTICE", ln=True, align='C')
        pdf.ln(15)
        
        pdf.set_font("Arial", 'B', 12)
        subject = random.choice(self.subjects)
        pdf.cell(200, 10, txt=f"Subject: {subject}", ln=True, align='L')
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True, align='L')
        pdf.ln(10)
        
        body_text = "This is an official communication regarding the changes in our operational procedures. " \
                    "Please be advised that effective immediately, new protocols are in place. " \
                    "All employees and partners are required to adhere to these guidelines to ensure safety and compliance."
        
        pdf.multi_cell(0, 10, txt=body_text)
        pdf.ln(20)
        pdf.cell(200, 10, txt="Management Team", ln=True, align='R')
        
        filename = os.path.join(self.output_dir, f"notice_{notice_id}.pdf")
        pdf.output(filename)
        return filename

if __name__ == "__main__":
    inv_gen = InvoiceGenerator()
    not_gen = NoticeGenerator()
    
    print("Generating 60 sample documents (30 Invoices, 30 Notices)...")
    
    for i in range(30):
        f = inv_gen.create_invoice(i)
        
    for i in range(30):
        f = not_gen.create_notice(i)
        
    print("Done! Check data/custom_dataset/")
