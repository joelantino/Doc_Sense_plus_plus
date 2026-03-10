import pandas as pd
import random

def generate_diverse_dataset(n=100):
    data = []
    
    vendors = ["Amazon", "Acme Corp", "TechWorld", "HealthPlus", "Global Logistics", "Starbucks", "Office Depot"]
    subjects = ["Policy Update", "Renovation Notice", "Employment Agreement", "Meeting Minutes", "Safety Protocol"]
    diagnoses = ["Healthy", "Mild fever", "Acute bronchitis", "Fractured radius", "Hypertension", "Type 2 Diabetes"]
    
    for i in range(n):
        doc_type = random.choice(["Invoice", "Notice", "Medical Report"])
        
        if doc_type == "Invoice":
            vendor = random.choice(vendors)
            amount = f"{random.randint(10, 5000)}.{random.randint(0, 99):02d}"
            date = f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            text = f"INVOICE {random.randint(1000,9999)}\nVendor: {vendor}\nDate: {date}\nTotal Amount: ${amount}\nItems: Consulting, Hardware, Software Licenses.\nPlease pay via bank transfer."
        
        elif doc_type == "Notice":
            subject = random.choice(subjects)
            date = f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            text = f"OFFICIAL NOTICE\nTo: All Employees\nFrom: HR Department\nDate: {date}\nSubject: {subject}\nThis is a formal communication regarding {subject.lower()}. Please ensure compliance with the new internal guidelines outlined in the handbook."
            
        elif doc_type == "Medical Report":
            patient = f"Patient {random.randint(100, 999)}"
            diagnosis = random.choice(diagnoses)
            date = f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            text = f"CITY MEDICAL CENTER\nPATIENT RECORD\nPatient: {patient}\nDate: {date}\nExamination Result: {diagnosis}\nNotes: Patient exhibits normal vital signs. Continue existing medication and monitor progress."
            
        data.append({"filename": f"{doc_type.lower()}_{i}.pdf", "text": text.replace('\n', ' '), "label": doc_type})
    
    df = pd.DataFrame(data)
    df.to_csv("data/training/dataset.csv", index=False)
    print(f"Generated {n} diverse training samples in data/training/dataset.csv")

if __name__ == "__main__":
    generate_diverse_dataset(200)
