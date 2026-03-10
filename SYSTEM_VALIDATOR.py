import os
import sys
import pandas as pd
from datetime import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from src.classification.model import DocumentClassifier
from src.extraction.layout_model import EntityExtractor
from src.agents.core_graph import DocSenseAgents, AgentState
from src.rag.rag_engine import RAGEngine

def validate_system():
    print("="*50)
    print("🚀 DOCSENSE++ DEEP VALIDATION ENGINE")
    print("="*50)
    
    results = {
        "Classifier": "FAIL",
        "Redaction": "FAIL",
        "RAG_Retrieval": "FAIL",
        "Agentic_Reasoning": "FAIL"
    }

    # 1. VALIDATE CLASSIFIER (Triple Opinion Check)
    print("\n[1/4] Validating Triple-Opinion Classifier...")
    clf = DocumentClassifier()
    clf.load_model()
    test_text = "This is a billing statement for CloudSync services totaling $500.00."
    pred, proba = clf.predict(test_text)
    print(f"   -> Result: {pred} (Confidence: {proba:.2f})")
    if pred == "Invoice":
        results["Classifier"] = "PASS"

    # 2. VALIDATE REDACTION (Privacy Check)
    print("\n[2/4] Validating Redaction Agent (Privacy)...")
    orchestrator = DocSenseAgents()
    pii_text = "Contact me at john.doe@email.com or call +1-555-010-1999."
    state: AgentState = {"text": pii_text, "doc_type": "Notice", "entities": {}, "actions": [], "validation_score": 0.0}
    redacted_state = orchestrator.redaction_agent(state)
    print(f"   -> Original: {pii_text}")
    print(f"   -> Masked: {redacted_state['redacted_text']}")
    if "[REDACTED_EMAIL]" in redacted_state['redacted_text'] and "[REDACTED_PHONE]" in redacted_state['redacted_text']:
        results["Redaction"] = "PASS"

    # 3. VALIDATE RAG (Knowledge Retrieval)
    print("\n[3/4] Validating RAG Retrieval (Semantic Memory)...")
    rag = RAGEngine()
    query = "Find documents related to CloudSync"
    try:
        search_results = rag.vs.similarity_search(query, k=1)
        if search_results:
            print(f"   -> Match Found: {search_results[0].metadata.get('filename', 'Unknown source')}")
            results["RAG_Retrieval"] = "PASS"
    except Exception as e:
        print(f"   -> RAG Error: {e}")

    # 4. VALIDATE AGENTIC PIPELINE (Full Graph)
    print("\n[4/4] Validating full LangGraph Pipeline...")
    full_test_state: AgentState = {
        "document_path": "test.pdf",
        "text": "OFFICIAL NOTICE: Your rent payment is overdue by 5 days. Please pay $1200.",
        "doc_type": "Notice",
        "entities": {"AMOUNT": "$1200"},
        "summary": "",
        "validation_score": 0.0,
        "compliance_results": [],
        "actions": [],
        "fraud_alerts": []
    }
    try:
        final_state = orchestrator.run_pipeline(full_test_state)
        print(f"   -> Agent Decisions: {final_state['actions']}")
        if final_state['actions']:
            results["Agentic_Reasoning"] = "PASS"
    except Exception as e:
        print(f"   -> Pipeline Error: {e}")

    # SUMMARY REPORT
    print("\n" + "="*50)
    print("🚩 FINAL VALIDATION SUMMARY")
    print("="*50)
    for k, v in results.items():
        icon = "✅" if v == "PASS" else "❌"
        print(f"{icon} {k:20}: {v}")
    print("="*50)

if __name__ == "__main__":
    validate_system()
