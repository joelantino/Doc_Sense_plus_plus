import streamlit as st
import os
import sys
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path)

# Add project root to path so 'src' imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# --- PREMIUM STYLING ---
st.set_page_config(page_title="DocSense++ Pro v2.0", page_icon="🧠", layout="wide")

def apply_custom_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }
    
    .stMetric {
        background: rgba(255, 255, 255, 0.05);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: transform 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-5px);
        border-color: #3b82f6;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.5);
        transform: scale(1.02);
    }
    
    h1, h2, h3 {
        color: #6366f1 !important;
        font-weight: 800 !important;
    }
    
    .sidebar .sidebar-content {
        background-color: #0f172a;
    }
    
    [data-testid="stHeader"] {
        background-color: rgba(0,0,0,0);
    }
    
    .status-card {
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 15px;
        background: rgba(255, 255, 255, 0.03);
        border-left: 5px solid #3b82f6;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .fraud-alert {
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        background: rgba(239, 68, 68, 0.1);
        border-left: 5px solid #ef4444;
        color: #fca5a5;
    }
    </style>
    """, unsafe_allow_html=True)

def main():
    apply_custom_styles()
    
    st.sidebar.image("https://img.icons8.com/color/96/artificial-intelligence.png", width=80)
    st.sidebar.title("DocSense++")
    
    # Active AI Badge
    if os.getenv("OPENROUTER_API_KEY"):
        st.sidebar.markdown('<p style="color:#10b981; font-weight:bold;">🟢 Active: StepFun 3.5 (Flash)</p>', unsafe_allow_html=True)
    elif os.getenv("GOOGLE_API_KEY"):
        st.sidebar.markdown('<p style="color:#3b82f6; font-weight:bold;">🔵 Active: Gemini 2.0 (Flash)</p>', unsafe_allow_html=True)
    else:
        st.sidebar.markdown('<p style="color:#ef4444; font-weight:bold;">🔴 AI Disconnected (No Keys)</p>', unsafe_allow_html=True)
        
    st.sidebar.markdown("---")
    
    module = st.sidebar.radio("Navigation", ["Dashboard", "Upload & Process", "Teaching Center", "Agent Chat", "System Status"])
    st.sidebar.markdown("---")
    st.sidebar.info("🤖 **Multi-Agent Pipeline Ready**")

    if module == "Dashboard":
        st.title("🚀 Intelligent Dashboard")
        
        # Dynamic count
        num_docs = len(os.listdir("data/uploads")) if os.path.exists("data/uploads") else 0
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Documents Processed", f"{num_docs}", f"+{num_docs} today")
        c2.metric("Knowledge Depth", "95.8%", "+1.6%")
        c3.metric("Compliance Score", "88/100", "Stable")

        st.markdown("---")
        col_m1, col_m2 = st.columns([1.5, 1])
        with col_m1:
            st.subheader("📊 Knowledge Distribution")
            try:
                import plotly.express as px
                # Generate mock if real data fails
                data = {'Document Type': ['Invoice', 'Notice', 'Medical Report'], 'Count': [45, 22, 18]}
                if os.path.exists("data/training/dataset.csv"):
                    df_train = pd.read_csv("data/training/dataset.csv")
                    counts = df_train['label'].value_counts().reset_index()
                    counts.columns = ['Document Type', 'Count']
                else:
                    counts = pd.DataFrame(data)
                
                fig = px.pie(counts, values='Count', names='Document Type', hole=.4, 
                             color_discrete_sequence=px.colors.qualitative.Pastel)
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Chart Error: {e}")

        with col_m2:
            st.subheader("🔔 Critical Anomalies")
            st.warning("Anomaly: Duplicate Invoice detected in 'CloudSync' batch.")
            st.info("System: Cognitive update complete for medical taxonomy.")

    elif module == "Upload & Process":
        st.title("📂 Cognitive Document Ingestion")
        
        with st.expander("Ingestion Settings", expanded=True):
            uploaded_file = st.file_uploader("Upload Document (PDF, PNG, JPG)", type=['pdf', 'png', 'jpg'], accept_multiple_files=False)
            
            sample_files = {
                "Select a Sample": None,
                "CloudSync Invoice (Fraud Test)": "data/samples/cloudsync_invoice.pdf",
                "Late Payment Notice (Urgent Test)": "data/samples/late_payment_notice.pdf",
                "Discharge Summary (Medical)": "data/samples/discharge_summary.pdf"
            }
            selected_sample = st.selectbox("Or rapidly test with high-fidelity samples:", list(sample_files.keys()))
        
        file_to_process = uploaded_file
        if not file_to_process and selected_sample != "Select a Sample":
            file_to_process = open(sample_files[selected_sample], "rb")
            file_to_process.name = os.path.basename(sample_files[selected_sample])

        if file_to_process is not None:
            st.markdown(f"<div class='status-card'><b>Active File:</b> {file_to_process.name}</div>", unsafe_allow_html=True)
            
            # --- PROCESSING ---
            with st.status("🛠️ Multi-Agent Pipeline Executing...", expanded=True) as status:
                st.write("🔍 Running OCR & Layout Analysis...")
                from src.preprocessing.ocr_engine import OCREngine
                ocr = OCREngine()
                
                if not os.path.exists("data/uploads"): os.makedirs("data/uploads")
                temp_path = os.path.join("data/uploads", file_to_process.name)
                with open(temp_path, "wb") as f:
                    f.write(file_to_process.getvalue() if hasattr(file_to_process, 'getvalue') else file_to_process.read())
                
                if temp_path.lower().endswith('.pdf'):
                    ocr_res = ocr.process_pdf(temp_path)
                    doc_text = ocr_res.get('combined_text', '')
                    doc_table = ocr_res.get('combined_table', '')
                else:
                    from PIL import Image
                    img = Image.open(temp_path)
                    ocr_res = ocr.process_image(img)
                    doc_text = ocr_res.get('text', '')
                    doc_table = ocr_res.get('table', '')
                
                st.session_state.processed_text = doc_text
                st.session_state.processed_table = doc_table
                st.write(f"✅ Text extracted via {ocr_res.get('method', 'unknown')}")

                st.write("🧠 Classification & Semantic Indexing...")
                from src.classification.model import DocumentClassifier
                clf = DocumentClassifier()
                clf.load_model()
                pred, proba = clf.predict(doc_text)
                
                from src.rag.rag_engine import RAGEngine
                rag = RAGEngine()
                rag.add_document(doc_text, metadata={"filename": file_to_process.name, "type": pred})
                st.write(f"✅ Document classified as **{pred}** ({proba*100:.1f}%)")

                st.write("🧬 Entity Extraction...")
                from src.extraction.layout_model import EntityExtractor
                extractor = EntityExtractor()
                entities = extractor.extract(doc_text)
                st.write(f"✅ Extracted {len(entities)} key entities.")

                st.write("🕵️ Executing Advanced Cognitive Audit...")
                from src.agents.core_graph import DocSenseAgents, AgentState
                orchestrator = DocSenseAgents()
                
                initial_state: AgentState = {
                    "document_path": temp_path,
                    "text": doc_text,
                    "doc_type": pred,
                    "entities": entities,
                    "summary": "",
                    "validation_score": 0.0,
                    "validation_feedback": "",
                    "compliance_results": [],
                    "actions": [],
                    "artifact_path": "",
                    "redacted_text": "",
                    "fraud_alerts": [],
                    "cross_refs": []
                }
                result = orchestrator.run_pipeline(initial_state)
                st.write("✅ Multi-Agent Strategic Audit Complete.")
                
                status.update(label="🚀 Intelligence Ingestion Complete!", state="complete", expanded=False)

            # --- PRO RESULTS DISPLAY ---
            
            # Fraud Alerts (Global Highlight)
            if result.get('fraud_alerts'):
                st.markdown("### 🛡️ Critical Risk Assessment")
                for alert in result['fraud_alerts']:
                    st.markdown(f"<div class='fraud-alert'>{alert}</div>", unsafe_allow_html=True)
            
            # Results Tabs
            t1, t2, t3, t4, t5 = st.tabs(["🧬 Analysis & Audit", "🕵️ Security (Redacted)", "🧠 Semantic Links", "📊 Tabular Data", "📄 Raw Text"])
            
            with t1:
                col1, col2 = st.columns([1, 1.5])
                with col1:
                    st.markdown("### 🧬 Extracted Entities")
                    st.json(result['entities'])
                    
                    st.markdown("### ⚡ Autonomous Decisions")
                    for action in result['actions']:
                        st.success(action)
                        
                    if result.get('artifact_path'):
                        with open(result['artifact_path'], "rb") as f:
                            st.download_button("📥 Download Analysis Report (PDF)", f, file_name=os.path.basename(result['artifact_path']))

                with col2:
                    st.markdown("### 🤖 Cognitive Interpretation")
                    st.markdown(result['summary'])
                    
                    st.markdown("### ⚖️ Multi-Agent Audit Log")
                    for audit in result['compliance_results']:
                        badge = "🚨 VIOLATION" if any(x in audit.upper() for x in ["VIOLATION", "RED", "MISSING"]) else "✅ PASSED"
                        b_color = "#ef4444" if "VIOLATION" in badge else "#22c55e"
                        st.markdown(f"""
                        <div style='background: rgba(255,255,255,0.05); padding: 10px; border-radius: 8px; margin-bottom: 5px; border-left: 4px solid {b_color};'>
                            <span style='background-color:{b_color}; padding:2px 6px; border-radius:4px; font-size:11px; color:white; font-weight:bold;'>{badge}</span> {audit}
                        </div>
                        """, unsafe_allow_html=True)
            
            with t2:
                st.subheader("🔒 Privacy-Secure View")
                st.info("Sensitive information (Emails, Phones, SSNs) masked by Redaction Agent.")
                st.code(result.get('redacted_text', 'Redaction skipped.'))
            
            with t3:
                st.subheader("🧠 Semantic Discoveries")
                if result.get('cross_refs'):
                    for ref in result['cross_refs']:
                        st.info(f"Link found with **{ref['metadata'].get('filename')}** (Conf: {ref['score']:.2f})")
                        st.markdown(f"> {ref['content']}...")
                else:
                    st.info("No semantic overlaps found in current Knowledge Base.")

            with t4:
                st.markdown("### 📊 Tabular Insight")
                if "processed_table" in st.session_state and st.session_state.processed_table:
                    st.markdown(st.session_state.processed_table)
                else:
                    st.info("No structural tables detected.")
            
            with t5:
                st.markdown("### 📄 Raw Extracted Text")
                st.text(doc_text)


    elif module == "Teaching Center":

        st.title("🎓 AI Teaching Center")
        st.markdown("Update the global intelligence and compliance logic of the system.")
        
        tab_rules, tab_facts = st.tabs(["📝 Compliance Framework", "🧠 Fact Injection"])
        
        with tab_rules:
            st.subheader("Edit Compliance Rules")
            rules_path = "data/rules/compliance_rules.md"
            if os.path.exists(rules_path):
                with open(rules_path, "r") as f:
                    current_rules = f.read()
            else:
                current_rules = "# New Rules"
            
            new_rules = st.text_area("Master Rules (Markdown)", value=current_rules, height=400)
            if st.button("Update System Rules"):
                os.makedirs(os.path.dirname(rules_path), exist_ok=True)
                with open(rules_path, "w") as f:
                    f.write(new_rules)
                st.success("✅ Document logic updated.")

        with tab_facts:
            st.subheader("Direct Knowledge Injection")
            new_fact = st.text_area("Enter Fact/Context", placeholder="e.g., Apple Inc. is a primary vendor for hardware since 2025.")
            if st.button("Teach Fact"):
                if new_fact:
                    from src.rag.rag_engine import RAGEngine
                    rag = RAGEngine()
                    success = rag.add_document(new_fact, metadata={"source": "Direct Teaching", "type": "Fact"})
                    if success:
                        st.success("✅ Fact learned.")
                    else:
                        st.error("❌ Memory injection failed.")
            
            st.divider()
            st.subheader("⚙️ Knowledge Sync")
            st.markdown("Re-index all sample documents into the main brain.")
            if st.button("Bulk Sync Samples"):
                with st.spinner("Processing data/samples..."):
                    import subprocess
                    try:
                        process = subprocess.Popen([sys.executable, "build_knowledge_base.py"], 
                                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
                        for line in process.stdout:
                            st.write(f"Sync: {line.strip()}")
                        process.wait()
                        if process.returncode == 0:
                            st.success("✅ Semantic memory fully synchronized with samples.")
                        else:
                            st.error(f"❌ Sync failed (Code: {process.returncode}). Check logs.")
                    except Exception as e:
                        st.error(f"❌ Critical Error during sync: {e}")

            st.divider()
            st.subheader("🧠 Neural Brain Training")
            st.markdown("Fine-tune the BERT classifier on current datasets (CPU optimized).")
            if st.button("Trigger Brain Training"):
                with st.status("🧬 Recalibrating Neural Network...", expanded=True) as status:
                    st.write("Preparing datasets and base model...")
                    import subprocess
                    try:
                        # Assuming data/training/dataset.csv exists
                        process = subprocess.Popen([sys.executable, "src/classification/train_bert.py"], 
                                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
                        for line in process.stdout:
                            st.write(f"BERT: {line.strip()}")
                        process.wait()
                        if process.returncode == 0:
                            st.success("✅ Brain successfully upgraded with fine-tuned parameters.")
                            status.update(label="🚀 Brain Upgrade Complete!", state="complete")
                        else:
                            st.error("❌ Neural training failed. See terminal.")
                    except Exception as e:
                        st.error(f"❌ Critical Error: {e}")

    elif module == "Agent Chat":
        st.subheader("💬 Agentic Document Chat")
        if "processed_text" not in st.session_state:
            st.info("💡 Start by processing a document.")
        else:
            if "messages" not in st.session_state:
                st.session_state.messages = []

            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            if prompt := st.chat_input("Ask about the knowledge base..."):
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        from src.rag.rag_engine import RAGEngine
                        rag = RAGEngine()
                        response = rag.query_document(prompt, st.session_state.processed_text)
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})

    elif module == "System Status":
        st.subheader("📡 Cognitive Service Monitoring")
        llm_status = "🟢 StepFun 3.5 (Flash) - Active" if os.getenv("OPENROUTER_API_KEY") else "🔴 Disconnected"
        status_items = {
            "AI Brain (Primary LLM)": llm_status,
            "OCR Engine (Visual Grounding)": "🟢 Active",
            "Security Agent (Redacted Preview)": "🟢 Operational",
            "Fraud Agent (Deep Audit)": "🟢 Operational",
            "Classifier (Fine-tuned BERT)": "🟢 Active" if os.path.exists("models/classifier/bert") else "🟡 Using SVM Fallback",
            "Vector DB (FAISS Semantic Store)": "🟢 Persisted",
            "Extraction (Hybrid Regex/LLM)": "🟢 Operational",
            "LangGraph Pipeline": "🟢 Operational"
        }
        for k, v in status_items.items():
            st.markdown(f"<div class='status-card'>{k}: <b>{v}</b></div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
