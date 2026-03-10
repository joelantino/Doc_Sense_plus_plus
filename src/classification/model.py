from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
import pandas as pd
import joblib
import os
import torch

class DocumentClassifier:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.svm_model = None
        self.bert_model = None
        self.tokenizer = None
        
    def load_model(self, model_dir="models/classifier"):
        # Load SVM
        svm_path = os.path.join(model_dir, "svm_model.pkl")
        if os.path.exists(svm_path):
            self.svm_model = joblib.load(svm_path)
            self.vectorizer = joblib.load(os.path.join(model_dir, "tfidf.pkl"))
            print("Classic SVM loaded.")

        # Load BERT (Fine-tuned)
        bert_path = os.path.join(model_dir, "bert")
        if os.path.exists(bert_path):
            try:
                from transformers import AutoTokenizer, AutoModelForSequenceClassification
                self.tokenizer = AutoTokenizer.from_pretrained(bert_path)
                self.bert_model = AutoModelForSequenceClassification.from_pretrained(bert_path)
                print("Fine-tuned Transformer (BERT) loaded.")
            except Exception as e:
                print(f"Failed to load BERT: {e}")

    def predict(self, text):
        """
        Triple Opinion System: BERT + SVM + LLM (Referee).
        """
        # 1. Primary: BERT
        bert_label, bert_proba = "Unknown", 0.0
        if self.bert_model and self.tokenizer:
            try:
                inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
                with torch.no_grad():
                    logits = self.bert_model(**inputs).logits
                predicted_class_id = logits.argmax().item()
                bert_label = self.bert_model.config.id2label[predicted_class_id]
                bert_proba = torch.softmax(logits, dim=1).max().item()
            except:
                pass

        # 2. Secondary: SVM
        svm_label, svm_proba = "Unknown", 0.0
        if self.svm_model and self.vectorizer:
            try:
                vec_res = self.vectorizer.transform([text])
                svm_label = self.svm_model.predict(vec_res)[0]
                svm_proba = self.svm_model.predict_proba(vec_res).max()
            except:
                pass

        # 3. Decision Logic & LLM Referee
        if bert_proba > 0.9 and bert_label != "Unknown":
            return bert_label, bert_proba
            
        if bert_label == svm_label and bert_proba > 0.7:
            return bert_label, bert_proba

        # If they disagree or low confidence, ask the LLM "Ref"
        print("--- Classification Conflict Detected. Calling LLM Referee ---")
        try:
            from src.rag.rag_engine import RAGEngine
            rag = RAGEngine()
            ref_prompt = f"""
            Analyze this document text and classify it into one of: 'Invoice', 'Notice', 'Medical Report'.
            Our models disagree: BERT={bert_label}, SVM={svm_label}.
            
            TEXT:
            {text[:500]}
            
            Return ONLY the label.
            """
            llm_label = rag.llm.invoke(ref_prompt).content.strip()
            # Clean label
            for candidate in ['Invoice', 'Notice', 'Medical Report']:
                if candidate.lower() in llm_label.lower():
                    return candidate, 0.95
        except:
             pass

        # Final Fallback
        return bert_label if bert_proba > svm_proba else svm_label, max(bert_proba, svm_proba)

    def train_svm(self, df):
        """Trains the fallback SVM model."""
        from sklearn.model_selection import train_test_split
        X = self.vectorizer.fit_transform(df['text'])
        y = df['label']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        self.svm_model = SVC(kernel='linear', probability=True)
        self.svm_model.fit(X_train, y_train)
        return self.svm_model
