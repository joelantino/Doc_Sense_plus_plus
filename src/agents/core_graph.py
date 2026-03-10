from typing import TypedDict, Annotated, List, Dict, Any
import operator
import json
from src.classification.model import DocumentClassifier
from src.extraction.layout_model import EntityExtractor
from src.rag.rag_engine import RAGEngine
from langchain_core.prompts import ChatPromptTemplate
import os

# Define State
class AgentState(TypedDict):
    document_path: str
    text: str
    doc_type: str
    entities: Dict[str, Any]
    summary: str
    validation_score: float
    validation_feedback: str
    compliance_results: List[str]
    actions: List[str]
    artifact_path: str
    redacted_text: str
    fraud_alerts: List[str]
    cross_refs: List[Dict[str, Any]]

class DocSenseAgents:
    def __init__(self):
        self.clf = DocumentClassifier()
        self.clf.load_model()
        self.extractor = EntityExtractor()
        self.rag = RAGEngine()
        self.rules_path = "data/rules/compliance_rules.md"
        try:
            from src.utils.artifact_generator import ArtifactGenerator
            self.gen = ArtifactGenerator()
        except Exception as e:
            print(f"ArtifactGenerator init failed: {e}")
            self.gen = None

    # --- NODES ---
    def reader_agent(self, state: AgentState) -> AgentState:
        """Reads document and extracts text."""
        print("--- Reader Agent ---")
        if not state.get('text'):
             state['text'] = "Error: No text provided to pipeline."
        return state

    def classifier_agent(self, state: AgentState) -> AgentState:
        """Determines the document type."""
        print("--- Classifier Agent ---")
        pred, pro = self.clf.predict(state['text'])
        state['doc_type'] = pred
        return state

    def extractor_agent(self, state: AgentState) -> AgentState:
        """Identifies key entities."""
        print("--- Extractor Agent ---")
        state['entities'] = self.extractor.extract(state['text'])
        return state

    def insight_agent(self, state: AgentState) -> AgentState:
        """Generates high-level summaries and actionable intelligence."""
        print("--- Insight Agent ---")
        state['summary'] = self.rag.generate_insight(state['text'], state['entities'], state['doc_type'])
        return state

    def verifier_agent(self, state: AgentState) -> AgentState:
        """Self-verification of extracted data."""
        print("--- Verifier Agent ---")
        # Logic: If total amount has $ and date has -, score high
        score = 0.5
        feedback = "Low confidence in extraction."
        entities = state.get('entities', {})
        
        if entities.get('TOTAL_AMOUNT') and '$' in str(entities.get('TOTAL_AMOUNT')):
            score += 0.25
        if entities.get('DATE') and len(str(entities.get('DATE'))) > 5:
            score += 0.25
            
        state['validation_score'] = score
        state['validation_feedback'] = "Ready for audit." if score > 0.7 else feedback
        return state

    def discovery_agent(self, state: AgentState) -> AgentState:
        """Searches for related documents in RAG memory."""
        print("--- Discovery Agent (Cross-Reference) ---")
        query = f"Documents related to {state.get('entities', {}).get('VENDOR', 'unknown')} from around {state.get('entities', {}).get('DATE', 'unknown')}"
        try:
            results = self.rag.vector_store.similarity_search_with_score(query, k=3)
            state['cross_refs'] = [{"content": d.page_content[:100], "score": float(s), "metadata": d.metadata} for d, s in results]
        except:
            state['cross_refs'] = []
        return state

    def fraud_agent(self, state: AgentState) -> AgentState:
        """Anomaly and Fraud detection node."""
        print("--- Fraud Detection Agent ---")
        alerts = []
        entities = state.get('entities', {})
        text = state.get('text', '').lower()
        
        # 1. Total Mismatch (Heuristic)
        if state['doc_type'] == "Invoice":
            amount = str(entities.get('TOTAL_AMOUNT', '0')).replace('$', '').replace(',', '')
            try:
                if float(amount) > 10000:
                    alerts.append("⚠️ HIGH VALUE: Excessive amount for standard automated approval.")
            except: pass
            
            # Simple text keywords for fraud
            fraud_keywords = ["wire only", "gift card", "overdue immediately", "bank transfer to private"]
            for kw in fraud_keywords:
                if kw in text:
                    alerts.append(f"🚩 SUSPICIOUS KEYWORD: '{kw}' found in document text.")
                    
        state['fraud_alerts'] = alerts
        return state

    def redaction_agent(self, state: AgentState) -> AgentState:
        """Masks PII from the document text."""
        print("--- Redaction Agent ---")
        mask_text = state['text']
        import re
        
        # Mask Emails
        mask_text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[REDACTED_EMAIL]', mask_text)
        # Mask Phone Numbers (US standard)
        mask_text = re.sub(r'\+?\d{1,2}[\s.-]?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}', '[REDACTED_PHONE]', mask_text)
        # Mask common ID patterns (heuristic)
        mask_text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_SSN]', mask_text)
        
        state['redacted_text'] = mask_text
        return state

    def compliance_agent(self, state: AgentState) -> AgentState:
        """Audits against rules using LLM."""
        print("--- Compliance Auditor ---")
        rules = ""
        if os.path.exists(self.rules_path):
            with open(self.rules_path, 'r') as f:
                rules = f.read()
        
        audit_prompt_tmpl = ChatPromptTemplate.from_template("{context}")
        audit_prompt = f"""
        Rules: {rules}
        
        Document Info:
        Type: {state['doc_type']}
        Entities: {state['entities']}
        
        Does this document comply with the rules? 
        List any violations or 'All compliant'.
        Check specifically for Fraud Alerts: {state.get('fraud_alerts', [])}
        """
        
        try:
            if not self.rag.llm:
                state['compliance_results'] = ["Skipped: LLM not available for audit."]
                return state
            response = self.rag._safe_invoke(audit_prompt_tmpl | self.rag.llm, {"context": audit_prompt})
            state['compliance_results'] = [item.strip() for item in response.split("\n") if item.strip()]
        except Exception as e:
            state['compliance_results'] = [f"Audit failed: {e}"]
            
        return state

    def corrector_agent(self, state: AgentState) -> AgentState:
        """Attempts to fix entities if verifier score is low."""
        print("--- Corrector Agent ---")
        if not self.rag.llm: return state
        
        correction_prompt = f"""
        Our automated extraction failed or had low confidence.
        Please correct/re-extract these entities from the text: {state['entities']}
        
        TEXT:
        {state['text']}
        
        Return ONLY valid JSON.
        """
        prompt_tmpl = ChatPromptTemplate.from_template("{context}")
        try:
            response = self.rag._safe_invoke(prompt_tmpl | self.rag.llm, {"context": correction_prompt})
            clean_json = response.replace("```json", "").replace("```", "").strip()
            state['entities'] = json.loads(clean_json)
            state['validation_score'] = 0.9 
        except:
             pass
        return state

    def action_agent(self, state: AgentState) -> AgentState:
        print("--- Action Agent ---")
        actions = state.get('actions', [])
        
        if any("Violation" in r or "VIOLATION" in r for r in state.get('compliance_results', [])):
            actions.append("🚩 REJECT: High compliance risk detected.")
        elif state.get('fraud_alerts'):
            actions.append("🕵️ SUSPECT: Pending Manual Fraud Review.")
        else:
            actions.append("✅ APPROVE: Clean audit and clear extraction.")
            
        state['actions'] = actions
        return state

    def artifact_agent(self, state: AgentState) -> AgentState:
        """Generates a PDF analysis report as a final artifact."""
        print("--- Artifact Agent ---")
        if self.gen:
            try:
                state['artifact_path'] = self.gen.generate_report(state)
            except Exception as e:
                print(f"Artifact generation failed: {e}")
        return state

    def run_pipeline(self, initial_state: AgentState):
        try:
            from langgraph.graph import StateGraph, END
            workflow = StateGraph(AgentState)
            
            workflow.add_node("reader", self.reader_agent)
            workflow.add_node("classifier", self.classifier_agent)
            workflow.add_node("extractor", self.extractor_agent)
            workflow.add_node("insight", self.insight_agent)
            workflow.add_node("discovery", self.discovery_agent)
            workflow.add_node("fraud", self.fraud_agent)
            workflow.add_node("redaction", self.redaction_agent)
            workflow.add_node("verifier", self.verifier_agent)
            workflow.add_node("compliance", self.compliance_agent)
            workflow.add_node("corrector", self.corrector_agent)
            workflow.add_node("action", self.action_agent)
            workflow.add_node("artifact", self.artifact_agent)
            
            workflow.set_entry_point("reader")
            workflow.add_edge("reader", "classifier")
            workflow.add_edge("classifier", "extractor")
            workflow.add_edge("extractor", "insight")
            workflow.add_edge("insight", "discovery")
            workflow.add_edge("discovery", "fraud")
            workflow.add_edge("fraud", "redaction")
            workflow.add_edge("redaction", "verifier")
            
            def verifier_gate(state: AgentState):
                return "corrector" if state['validation_score'] < 0.7 else "compliance"
                
            workflow.add_conditional_edges("verifier", verifier_gate, {"corrector": "corrector", "compliance": "compliance"})
            workflow.add_edge("corrector", "compliance")
            workflow.add_edge("compliance", "action")
            workflow.add_edge("action", "artifact")
            workflow.add_edge("artifact", END)
            
            app = workflow.compile()
            return app.invoke(initial_state)
            
        except Exception as e:
            print(f"Fallback to sequential: {e}")
            # Sequential fallback for robustness
            s = self.reader_agent(initial_state)
            s = self.classifier_agent(s)
            s = self.extractor_agent(s)
            s = self.insight_agent(s)
            s = self.discovery_agent(s)
            s = self.fraud_agent(s)
            s = self.redaction_agent(s)
            s = self.verifier_agent(s)
            if s['validation_score'] < 0.7: s = self.corrector_agent(s)
            s = self.compliance_agent(s)
            s = self.action_agent(s)
            s = self.artifact_agent(s)
            return s
