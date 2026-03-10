import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
import time
import random

# 1. Root Discovery
def find_root():
    p = os.path.abspath(os.path.dirname(__file__))
    for _ in range(5):
        if ".env" in os.listdir(p): return p
        p = os.path.dirname(p)
    return p

ROOT = find_root()
load_dotenv(os.path.join(ROOT, ".env"))

class RAGEngine:
    def __init__(self, persist_dir="data/faiss"):
        self.or_key = os.getenv("OPENROUTER_API_KEY")
        self.gg_key = os.getenv("GOOGLE_API_KEY")
        self.llm = None
        self.embeddings = None
        self.persist_directory = os.path.join(ROOT, persist_dir)
        
        # 1. LLM Initialization (Primary: StepFun 3.5 Flash)
        if self.or_key:
            try:
                self.llm = ChatOpenAI(
                    model="stepfun/step-3.5-flash:free",
                    openai_api_key=self.or_key,
                    openai_api_base="https://openrouter.ai/api/v1",
                    default_headers={
                        "HTTP-Referer": "https://docsenseplusplus.local",
                        "X-Title": "DocSense++ Pro"
                    }
                )
                print("DEBUG: StepFun 3.5 Flash Active (Exclusive).")
            except Exception as e:
                print(f"DEBUG: StepFun Init Error: {e}")

        # Embeddings (Required for FAISS)
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=self.gg_key)
            self.embeddings.embed_query("test")
        except:
            from langchain_huggingface import HuggingFaceEmbeddings
            self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        # Vector Store
        try:
            if os.path.exists(os.path.join(self.persist_directory, "index.faiss")):
                self.vs = FAISS.load_local(self.persist_directory, self.embeddings, allow_dangerous_deserialization=True)
            else:
                self.vs = FAISS.from_texts(["System Initialized"], self.embeddings)
        except: self.vs = None

    def add_document(self, text, metadata=None):
        if not self.vs: return False
        try:
            ts = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
            self.vs.add_texts(ts.split_text(text), metadatas=[metadata]*len(ts.split_text(text)) if metadata else None)
            self.vs.save_local(self.persist_directory)
            return True
        except: return False

    # Global throttle state to coordinate multiple agents
    _last_call_time = 0.0

    def _safe_invoke(self, chain, inputs):
        """Ultra-resilient throttle for StepFun Free Tier."""
        last_error = "Unknown"
        for attempt in range(6):
            try:
                # 16 RPM = 1 request every 3.75s. We use 5.0s to be 'Pro-Safe'
                min_interval = 5.0 
                current_time = time.time()
                elapsed = current_time - RAGEngine._last_call_time
                
                if elapsed < min_interval:
                    wait_needed = min_interval - elapsed
                    time.sleep(wait_needed)
                
                RAGEngine._last_call_time = time.time()
                # Run the chain
                response = chain.invoke(inputs)
                return response.content
                
            except Exception as e:
                err_msg = str(e).lower()
                last_error = str(e)
                if any(x in err_msg for x in ["429", "rate limit", "throttle", "reached"]):
                    # Progressive cooling: 5s, 10s, 20s...
                    wait_time = (5 * (attempt + 1)) + random.uniform(1, 5)
                    print(f"DEBUG: Brain Cooling Down... (Attempt {attempt+1}/6, waiting {wait_time:.1f}s)")
                    time.sleep(wait_time)
                else:
                    return f"Brain Error: {last_error}"
                    
        return f"System Saturated: The StepFun free-tier is currently overwhelmed. Detail: {last_error}. Please wait 2 minutes."

    def query_document(self, query, context=""):
        if not self.llm: return "AI Offline."
        
        vault = ""
        if self.vs:
            try:
                # Limit to top 3 hits to save tokens/pacing
                hits = self.vs.similarity_search(query, k=3)
                vault = "\n\nVAULT RECORDS:\n" + "\n".join([h.page_content[:500] for h in hits])
            except: pass
            
        full_ctx = f"CONTEXT:\n{context[:2000]}\n{vault}"
        prompt = ChatPromptTemplate.from_template("Use provided context to answer accurately. \nContext: {ctx}\nQuery: {query}")
        try:
            return self._safe_invoke(prompt | self.llm, {"ctx": full_ctx, "query": query})
        except Exception as e: return f"Query Logic Error: {e}"

    def generate_insight(self, text, entities, doc_type):
        if not self.llm: return "AI Offline."
        prompt = ChatPromptTemplate.from_template("Analyze {type}. Entities: {entities}. Text: {text}. Summary and Risks.")
        try:
            return self._safe_invoke(prompt | self.llm, {"type": doc_type, "entities": entities, "text": text})
        except: return "Insight unavailable."
