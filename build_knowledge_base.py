import os
import sys
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from src.preprocessing.ocr_engine import OCREngine
from src.rag.rag_engine import RAGEngine
from src.classification.model import DocumentClassifier

def bootstrap_knowledge_base():
    print("Starting Knowledge Base Bootstrap...")
    
    ocr = OCREngine()
    rag = RAGEngine()
    clf = DocumentClassifier()
    clf.load_model()
    
    sample_dir = "data/samples"
    if not os.path.exists(sample_dir):
        print(f"Sample directory {sample_dir} not found.")
        return

    samples = [f for f in os.listdir(sample_dir) if f.endswith('.pdf') or f.endswith('.png') or f.endswith('.jpg')]
    
    print(f"Found {len(samples)} samples to index.")
    
    for sample in samples:
        path = os.path.join(sample_dir, sample)
        print(f"Processing: {sample}...")
        
        try:
            # 1. OCR
            if path.lower().endswith('.pdf'):
                res = ocr.process_pdf(path)
                text = res.get('combined_text', '')
            else:
                from PIL import Image
                img = Image.open(path)
                res = ocr.process_image(img)
                text = res.get('text', '')
            
            if not text or len(text) < 10:
                print(f"Skipping {sample}: No text extracted.")
                continue
                
            # 2. Classify
            pred, prob = clf.predict(text)
            print(f"Classified as: {pred} ({prob*100:.1f}%)")
            
            # 3. Add to RAG
            success = rag.add_document(text, metadata={"filename": sample, "category": pred, "source": "bootstrap"})
            if success:
                print(f"Indexed {sample} into FAISS Knowledge Base.")
            else:
                print(f"Failed to index {sample}.")
                
        except Exception as e:
            print(f"Error processing {sample}: {e}")
            
    print("Knowledge Base Build Complete!")
    print(f"Vector Store Location: {rag.persist_directory}")

if __name__ == "__main__":
    bootstrap_knowledge_base()
