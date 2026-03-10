import os
import pandas as pd
from src.agents.core_graph import DocSenseAgents, AgentState
from src.preprocessing.ocr_engine import OCREngine
from src.classification.model import DocumentClassifier
from src.extraction.layout_model import EntityExtractor
from src.rag.rag_engine import RAGEngine

class BatchProcessor:
    def __init__(self):
        self.orchestrator = DocSenseAgents()
        self.ocr = OCREngine()
        self.clf = DocumentClassifier()
        self.clf.load_model()
        self.extractor = EntityExtractor()
        self.rag = RAGEngine()

    def process_folder(self, folder_path):
        """
        Processes an entire directory of documents and generates a summary report.
        """
        if not os.path.exists(folder_path):
            return {"error": "Folder not found."}

        files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.pdf', '.png', '.jpg'))]
        results = []

        print(f"🚀 Batch Processing {len(files)} files...")
        
        for file in files:
            path = os.path.join(folder_path, file)
            print(f"🔍 Processing {file}...")
            
            try:
                # 1. Base Processing
                if path.lower().endswith('.pdf'):
                    ocr_res = self.ocr.process_pdf(path)
                    text = ocr_res.get('combined_text', '')
                else:
                    from PIL import Image
                    img = Image.open(path)
                    ocr_res = self.ocr.process_image(img)
                    text = ocr_res.get('text', '')

                pred, _ = self.clf.predict(text)
                self.rag.add_document(text, metadata={"filename": file, "type": pred})
                entities = self.extractor.extract(text)
                summary = self.rag.generate_insight(text, entities, doc_type=pred)

                # 2. Agentic Audit
                initial_state: AgentState = {
                    "document_path": path,
                    "text": text,
                    "doc_type": pred,
                    "entities": entities,
                    "summary": summary,
                    "validation_score": 0.0,
                    "validation_feedback": "",
                    "compliance_results": [],
                    "actions": [],
                    "artifact_path": "",
                    "redacted_text": "",
                    "fraud_alerts": [],
                    "cross_refs": []
                }
                
                final_state = self.orchestrator.run_pipeline(initial_state)
                results.append({
                    "filename": file,
                    "type": pred,
                    "compliance": "PASS" if not any("VIOLATION" in r for r in final_state['compliance_results']) else "FAIL",
                    "fraud": "YES" if final_state.get('fraud_alerts') else "NO",
                    "action": final_state['actions'][0] if final_state['actions'] else "None"
                })
            except Exception as e:
                print(f"❌ Failed to process {file}: {e}")

        # Generate Batch Export
        df = pd.DataFrame(results)
        export_path = os.path.join("data/artifacts", f"batch_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        df.to_csv(export_path, index=False)
        return {"processed": len(results), "report": export_path, "data": results}

if __name__ == "__main__":
    from datetime import datetime
    bp = BatchProcessor()
    # Test on samples
    print(bp.process_folder("data/samples"))
