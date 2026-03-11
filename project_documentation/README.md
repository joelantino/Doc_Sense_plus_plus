# DocSense++: Agentic Generative Document Understanding System

**DocSense++** is an intelligent document understanding system bridging Classical AI, Deep Learning, and Agentic Generative AI. It treats documents not just as text, but as actionable data sources with a self-validating architecture.

## 🚀 Key Features
- **Smart Classification**: Uses ML (SVM/RF) and DL (BERT) to categorize documents (Invoices, Notices, Medical Reports).
- **Layout-Aware Extraction**: Leverages LayoutLM to extract entities (Dates, Amounts) while understanding spatial structure.
- **Agentic Reasoning**: Autonomous agents (LangGraph) for reading, reasoning, and taking action (e.g., drafting emails).
- **Self-Validation Layer**: A novel loop where the Verifier Agent cross-checks LLM hallucinations against extracted ground truth.
- **Generative Explanations**: RAG-based simple summaries for complex technical documents.

## 🏗️ System Architecture
The pipeline consists of 6 core modules:
1.  **Preprocessing**: OCR (Tesseract), noise removal, layout analysis.
2.  **Classification**: Identifying document type.
3.  **Extraction**: Key/Value pair extraction using LayoutLM.
4.  **Generative AI**: RAG pipeline for Q&A and summarization.
5.  **Agentic Workflow**: Multi-agent system for complex reasoning.
6.  **Self-Validation**: Consistency checks between Extraction and Generation.

## 🛠️ Technology Stack
-   **Core**: Python 3.10+
-   **UI**: Streamlit
-   **OCR**: Tesseract (pytesseract)
-   **DL Models**: PyTorch, Transformers (LayoutLM, BERT)
-   **Agents**: LangGraph, LangChain
-   **Vector DB**: ChromaDB

## 📂 Directory Structure
-   `src/`: Source code modules.
    -   `preprocessing/`: Image processing and OCR.
    -   `classification/`: Document classification models.
    -   `extraction/`: Entity extraction logic.
    -   `agents/`: LangGraph agent definitions.
    -   `rag/`: RAG pipeline and vector store.
    -   `app.py`: Main Streamlit application.
-   `data/`: Datasets (Synthetic/Real).
-   `models/`: Saved model weights.

## ⚡ Installation
1.  Install Tesseract OCR on your system.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the application:
    ```bash
    streamlit run src/app.py
    ```
