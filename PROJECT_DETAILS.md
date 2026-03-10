# DocSense++ Pro: Project Technical Details

## 📖 Project Overview
**DocSense++** is an industrial-grade Agentic Document Understanding System. It combines Classical Machine Learning, Deep Learning transformers, and Generative AI Agents to transform unstructured documents (PDFs/Images) into validated, actionable intelligence.

---

## � State-of-the-Art (SOTA) Comparison & Innovations
DocSense++ stands apart from existing industrial solutions (like Amazon Textract or standard RAG pipelines) through several key architectural innovations.

### 1. Common "World" Technology vs. DocSense++ Innovation
| Technology Area | Industry Standard Approach | **DocSense++ Innovation** |
| :--- | :--- | :--- |
| **Classification** | Single-model (LLM or BERT) approach. | **Triple-Opinion System**: Combines BERT (Neural), SVM (Fallback), and LLM (Referee) to eliminate "classification hallucinations." |
| **Data Privacy** | Manual masking or basic Regex. | **Agentic Redaction**: A specialized LangGraph agent that contextually identifies PII (SSNs, Emails) and masks them *before* the synthesis stage. |
| **Knowledge Management** | Static Vector Databases. | **Dynamic Brain Injection**: A "Teaching Center" that allows users to inject new facts or compliance rules into the RAG memory mid-session without retraining. |
| **Audit & Trust** | Black-box LLM summaries. | **Multi-Agent Cognitive Audit**: Separate Fraud, Compliance, and Security agents provide a multi-layered verification report instead of just a summary. |
| **Structural Logic** | Linear pipelines. | **Cyclic Graph Reasoning**: Uses LangGraph to allow agents to "re-read" or "re-verify" data if anomalies are detected during extraction. |

### 🛠️ Key Innovation Highlights:

*   **🏆 The "LLM Referee" Paradox**: Most systems struggle when a localized model (BERT) disagrees with a global one. DocSense++ implements a unique "Referee" logic where an LLM analyzes the *conflict* between models rather than just the document text.
*   **🏆 Zero-Retrain Logic**: Traditional systems require model retraining for new vendor rules. DocSense++ uses **Context-Aware Semantic Rules**, allowing the system to follow new laws (e.g., "Invoices from China now require Form 8A") simply by typing them into the UI.
*   **🏆 Layout-Preserving OCR Injection**: Unlike simple text scrapers, our OCR engine injects layout metadata into the RAG prompt, helping the AI understand header-row relationships in complex tables.

---

## �🏗️ 1. System Architecture
The project follows a modular, pipeline-based approach orchestrated by **LangGraph**.

### Core Modules:
1.  **Preprocessing Engine**: Uses `pytesseract` for OCR and custom logic to preserve layout structure during text extraction.
2.  **Triple-Opinion Classifier**:
    *   **Primary**: Fine-tuned **DistilBERT** (Transformer) for semantic understanding.
    *   **Secondary**: **SVM with TF-IDF** (Classical ML) for high-speed fallback.
    *   **Referee**: An **LLM (StepFun 3.5)** that resolves conflicts if BERT and SVM disagree or have low confidence.
3.  **Hybrid Entity Extractor**:
    *   Uses **Regex** for high-precision data (Dates, SSNs, Amounts).
    *   Uses **LLM Extraction** for contextual data (Vendor Names, Line Items) returned in structured JSON.
4.  **Agentic Workflow (LangGraph)**:
    *   **Security Agent**: Automatically redacts PII (Emails, Phones) for the preview.
    *   **Fraud Agent**: Analyzes metadata and text for common fraud patterns.
    *   **Compliance Agent**: Validates the document against rules stored in `data/rules/compliance_rules.md`.
5.  **RAG Knowledge Base**:
    *   **Vector DB**: FAISS (Facebook AI Similarity Search).
    *   **Embeddings**: Google Generative AI (`models/embedding-001`).
    *   **Retrieval**: Semantic similarity search to find cross-references in past documents.

---

## 📂 2. Dataset Information
The system is trained on a synthetic but high-fidelity dataset located in `data/training/dataset.csv`.

*   **Total Samples**: ~200 documents.
*   **Classes**:
    1.  `Invoice`: Financial billing documents.
    2.  `Notice`: Legal or official notifications (e.g., Late Payment, Rent).
    3.  `Medical Report`: Discharge summaries and health records.
*   **Format**: CSV with `text` and `label` columns, specifically formatted for transformer training.

---

## 🧠 3. Model & Training Info

### BERT Fine-Tuning
*   **Base Model**: `distilbert-base-uncased`.
*   **Training Script**: `src/classification/train_bert.py`.
*   **Hyperparameters**:
    *   Epochs: 3
    *   Learning Rate: 2e-5
    *   Batch Size: 8
    *   Weight Decay: 0.01
*   **Optimization**: CPU-optimized training using the HuggingFace `Trainer` API.

### SVM Training
*   **Model**: Linear Support Vector Machine.
*   **Vectorizer**: TF-IDF with 1000 features.
*   **Purpose**: Acts as a "Safety Net" when the transformer engine is offline or uncertain.

---

## ⚡ 4. How to Run the Project

### Prerequisites
*   Python 3.10+
*   Tesseract OCR installed on the system path.
*   API Keys in `.env`: `GOOGLE_API_KEY` and `OPENROUTER_API_KEY`.

### Step-by-Step Launch
1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Bootstrap Knowledge Base**:
    Sync the sample documents into the semantic memory:
    ```bash
    python build_knowledge_base.py
    ```
3.  **Train the High-Level Brain (Optional)**:
    Only if you want to update the BERT classifier on new data:
    ```bash
    python src/classification/train_bert.py
    ```
4.  **Launch the Dashboard**:
    Use the provided batch file or command:
    ```bash
    run_app.bat
    # OR
    streamlit run src/app.py
    ```

---

## 🧪 5. Testing Information

### Manual Testing
Upload files from `data/samples/` to verify the pipeline:
*   `cloudsync_invoice.pdf`: Tests Invoice classification and fraud patterns.
*   `late_payment_notice.pdf`: Tests Notice classification and urgency detection.
*   `discharge_summary.pdf`: Tests Medical Report classification and redaction.

### Knowledge Sync Testing
Verify that `build_knowledge_base.py` successfully creates a `data/faiss/index.faiss` file. This confirms the RAG system is ready for "Agent Chat".

### Cognitive Audit Testing
The system should trigger a **"Critical Risk Assessment"** (Red Alert) if it detects anomalies in the `cloudsync_invoice.pdf`.

---

## 🛠️ 6. Technologies Used
*   **Interface**: Streamlit
*   **NLP**: Transformers (HuggingFace), LangChain, LangGraph.
*   **Vision**: Pytesseract, Pillow.
*   **Data Science**: Scikit-Learn, Pandas, Numpy, FAISS.
*   **LLMs**: StepFun 3.5 (Primary via OpenRouter), Gemini 2.0 (Backup).
