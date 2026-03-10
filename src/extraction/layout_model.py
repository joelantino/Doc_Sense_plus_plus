import re
import os
from dotenv import load_dotenv

load_dotenv()

class EntityExtractor:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.or_key = os.getenv("OPENROUTER_API_KEY")
        self.llm = None
        
        if self.or_key:
            try:
                from langchain_openai import ChatOpenAI
                self.llm = ChatOpenAI(
                    model="stepfun/step-3.5-flash:free",
                    openai_api_key=self.or_key,
                    openai_api_base="https://openrouter.ai/api/v1"
                )
            except Exception as e:
                print(f"OpenRouter Extractor Init failed: {e}")

        if not self.llm and self.api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
            except Exception as e:
                print(f"Gemini Extractor Init failed: {e}")

    def extract(self, text):
        """
        Hybrid Extraction: Fast Regex + Intelligent LLM refinement.
        """
        # 1. Regex Pass (Fast)
        results = self._regex_extract(text)
        
        # 2. LLM Pass (Deep)
        if self.llm:
            llm_results = self._llm_extract(text)
            # Merge: LLM overrides or fills gaps
            results.update(llm_results)
            
        return results

    def _llm_extract(self, text):
        """Uses LLM to find entities missed by regex."""
        from langchain_core.prompts import ChatPromptTemplate
        import json

        prompt = ChatPromptTemplate.from_template("""
        Extract the following entities from the document text in JSON format:
        - VENDOR (Company name)
        - TOTAL_AMOUNT (Include currency)
        - DATE (YYYY-MM-DD format if possible)
        - COMPONENT_PARTS (List of items or key sections)
        - CONFIDENCE_SCORE (Overall confidence 0-1)

        If an entity is not found, use "null".
        Return ONLY valid JSON.

        TEXT:
        {text}
        """)

        try:
            response = self.llm.invoke(prompt.format(text=text))
            # Clean response for JSON parsing
            clean_content = response.content.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_content)
        except Exception as e:
            print(f"LLM Extraction failed: {e}")
            import traceback
            traceback.print_exc()
            return {}

    def _regex_extract(self, text):
        data = {}
        # Date Pattern (YYYY-MM-DD or MM/DD/YYYY)
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})|(\d{1,2}/\d{1,2}/\d{4})', text)
        if date_match:
            data['DATE'] = date_match.group(0)
            
        # Amount Pattern ($XX.XX)
        amount_match = re.search(r'\$\s?(\d+(?:,\d{3})*(?:\.\d{2})?)', text)
        if amount_match:
            data['TOTAL_AMOUNT'] = f"${amount_match.group(1)}"
            
        # Vendor (heuristic: looks for "Vendor: X" or "From: X")
        vendor_match = re.search(r'(?:Vendor|From):\s*([A-Za-z0-9 ]+)', text, re.I)
        if vendor_match:
            data['VENDOR'] = vendor_match.group(1).strip()
            
        return data
