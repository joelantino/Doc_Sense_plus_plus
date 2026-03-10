import os
import sys
from dotenv import load_dotenv

# Ensure we are in the right directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.rag.rag_engine import RAGEngine
from src.preprocessing.ocr_engine import OCREngine

def test_linkage():
    load_dotenv()
    rag = RAGEngine()
    ocr = OCREngine()
    
    # 1. Load context
    cloudsync_res = ocr.process_pdf("data/samples/cloudsync_invoice.pdf")
    active_text = cloudsync_res.get('combined_text', '')
    
    # 2. Query
    query = "Compare the CloudSync invoice with any other invoices in the system. Are the amounts consistent?"
    response = rag.query_document(query, active_doc_context=active_text)
    
    # Save result to a file with utf-8
    with open("final_comparison.txt", "w", encoding="utf-8") as f:
        f.write(response)
    print("DONE_SUCCESS")

if __name__ == "__main__":
    test_linkage()
