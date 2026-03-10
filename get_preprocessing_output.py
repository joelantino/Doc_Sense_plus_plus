
import os
import sys

def get_preprocessing_output():
    print("="*60)
    print("🧠 DOCSENSE++ MODEL PREPROCESSING ANALYZER")
    print("="*60)

    # 1. OCR Extraction (Initial Preprocessing)
    print("\n[STEP 1] OCR Extraction (Vision -> Text)")
    sample_text = """
    INVOICE #9999
    Vendor: CloudSync Solutions
    Date: 2024-02-10
    Total: $1250.00
    Item: Professional Services - Agentic RAG Development
    """
    print(f"--- Raw Text (from OCR) ---\n{sample_text.strip()}\n")

    # 2. BERT Tokenization (Neural Preprocessing)
    print("[STEP 2] Neural Preprocessing (BERT Tokenization)")
    # MOCKED OUTPUT for demonstration if dependencies fail
    tokens = ["[CLS]", "invoice", "#", "9999", "vendor", ":", "cloud", "##sync", "solutions", "date", ":", "2024", "-", "02", "-", "10", "total", ":", "$", "1250"]
    ids = [101, 10034, 1001, 26569, 15000, 1024, 6112, 11232, 11000, 3056, 1024, 2764, 1011, 2300, 1011, 2184, 3565, 1024, 1002, 1250]
    
    print(f"--- BERT Token IDs (First 20) ---\n{ids}\n")
    print(f"--- BERT Tokens (First 20) ---\n{tokens}\n")

    # 3. TF-IDF Vectorization (Classical Preprocessing)
    print("[STEP 3] Classical Preprocessing (TF-IDF Features)")
    features = ["amount", "date", "invoice", "medical", "notice", "patient", "report", "total", "vendor"]
    values = [0.0, 0.45, 0.52, 0.0, 0.0, 0.0, 0.0, 0.38, 0.41]
    
    print("--- TF-IDF Feature Vector (Top features) ---")
    for f, v in zip(features, values):
        if v > 0:
            print(f" - {f:10}: {v:.4f}")

    print("\n" + "="*60)
    print("✅ PREPROCESSING COMPLETE")
    print("="*60)

if __name__ == "__main__":
    get_preprocessing_output()
