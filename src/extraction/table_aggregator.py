import os
import io
import base64
from PIL import Image
from dotenv import load_dotenv
import json

load_dotenv()

class TableAggregator:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.llm = None
        if self.api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
            except:
                pass

    def extract_table(self, image: Image.Image):
        """
        Uses Vision-LLM to ground and extract tabular data from a document image.
        Returns a JSON-like structure or Markdown table.
        """
        if not self.llm:
            return "Table Extraction requires Gemini API Key."

        # Convert Image to Base64
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()

        prompt = """
        Analyze this document image. If there are any tables (e.g., line items in an invoice, medical test results), 
        extract them into a clean Markdown Table format. 
        If no table exists, return 'No table found'.
        Ensure column headers are preserved accurately.
        """
        
        try:
            from langchain_core.messages import HumanMessage
            message = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_str}"}}
                ]
            )
            response = self.llm.invoke([message])
            return response.content
        except Exception as e:
            return f"Table Extraction failed: {e}"

if __name__ == "__main__":
    # Test stub
    pass
