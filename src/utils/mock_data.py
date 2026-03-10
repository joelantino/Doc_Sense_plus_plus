import pandas as pd
import random
import os

def generate_mock_data(output_path="data/processed_text.csv"):
    os.makedirs("data", exist_ok=True)
    
    data = []
    
    # Generate Invoices
    for i in range(30):
        text = f"INVOICE #{i} Date: 2024-01-01 Vendor: MockVendor Item: Service Qty: 1 Price: $100.00 Total: $100.00 Thank you for your business."
        data.append({"filename": f"invoice_{i}.pdf", "text": text, "label": "Invoice"})
        
    # Generate Notices
    for i in range(30):
        text = f"OFFICIAL NOTICE #{i} Date: 2024-01-01 Subject: Policy Update. Please be advised that the new protocols are in effect. Compliance is mandatory. Management."
        data.append({"filename": f"notice_{i}.pdf", "text": text, "label": "Notice"})
        
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"Generated mock data at {output_path} with {len(df)} samples.")

if __name__ == "__main__":
    generate_mock_data()
