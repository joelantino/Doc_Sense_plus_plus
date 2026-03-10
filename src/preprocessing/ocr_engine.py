import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import cv2
import numpy as np
import os
from dotenv import load_dotenv

load_dotenv()

class OCREngine:
    def __init__(self, tesseract_cmd=None):
        """
        Initialize OCR Engine.
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        # Check if tesseract is available
        self.tesseract_available = True
        try:
            pytesseract.get_tesseract_version()
        except:
            self.tesseract_available = False
            print("Tesseract not found in PATH. Will use Gemini Vision as fallback.")

        # Initialize AI for AI-OCR
        self.ai_model = None
        api_key = os.getenv("GOOGLE_API_KEY")
        or_key = os.getenv("OPENROUTER_API_KEY")

        if or_key:
            try:
                from langchain_openai import ChatOpenAI
                self.ai_model = ChatOpenAI(
                    model="stepfun/step-3.5-flash:free", 
                    openai_api_key=or_key,
                    openai_api_base="https://openrouter.ai/api/v1"
                )
            except:
                pass

        if not self.ai_model and api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.ai_model = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
            except:
                pass

    def process_image(self, image: Image.Image):
        """
        Process a single PIL Image.
        Returns:
            dict: Contains 'text' (raw string), 'table' (markdown), and metadata.
        """
        if image.mode != 'RGB':
            image = image.convert('RGB')

        res = {"text": "", "table": "", "method": "tesseract"}

        # 1. Text Extraction Pass
        if self.tesseract_available:
            try:
                res["text"] = pytesseract.image_to_string(image)
            except Exception as e:
                print(f"Tesseract failed: {e}. Falling back to AI-OCR.")
        
        if not res["text"].strip() and self.ai_model:
            ai_res = self._ai_process_image(image)
            res["text"] = ai_res.get("text", "")
            res["method"] = "gemini-vision"

        # 2. Table Grounding Pass
        try:
            from src.extraction.table_aggregator import TableAggregator
            aggregator = TableAggregator()
            res["table"] = aggregator.extract_table(image)
        except Exception as e:
             res["table"] = f"Table extraction skipped/failed: {e}"
        
        return res

    def _ai_process_image(self, image: Image.Image):
        """Uses Gemini Vision to extract text from image."""
        from langchain_core.messages import HumanMessage
        import io
        import base64

        # Convert PIL to base64
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

        message = HumanMessage(
            content=[
                {"type": "text", "text": "Extract all text from this document image exactly as it appears. Maintain the layout structure if possible."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}},
            ]
        )
        
        try:
            response = self.ai_model.invoke([message])
            return {"text": response.content, "data": {}, "image": image, "method": "gemini-vision"}
        except Exception as e:
            return {"text": f"AI-OCR Error: {e}", "error": str(e)}

    def process_pdf(self, pdf_path: str):
        """
        Convert PDF to images and process each page.
        """
        try:
            # We need poppler for this. On Windows, this is often missing.
            images = convert_from_path(pdf_path)
            full_text = []
            full_tables = []
            results = []
            for i, img in enumerate(images):
                page_result = self.process_image(img)
                page_result['page_num'] = i + 1
                results.append(page_result)
                full_text.append(page_result.get('text', ''))
                if page_result.get('table'):
                    full_tables.append(f"### Page {i+1}\n{page_result['table']}")
            
            return {
                "pages": results,
                "combined_text": "\n\n--- Page Break ---\n\n".join(full_text),
                "combined_table": "\n\n".join(full_tables)
            }
        except Exception as e:
            # If poppler fails, we might try to read PDF text directly if it's a digital PDF
            print(f"PDF Image conversion failed: {e}")
            return self._fallback_pdf_read(pdf_path)

    def _fallback_pdf_read(self, pdf_path):
        """Simple text extraction for digital PDFs if poppler is missing."""
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return {"combined_text": text, "method": "pypdf2"}
        except Exception as e:
            return {"error": f"Failed to read PDF: {e}"}
