import os
import pandas as pd
from src.preprocessing.ocr_engine import OCREngine
from tqdm import tqdm

class DatasetLoader:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.ocr = OCREngine()
        
    def load_custom_dataset(self):
        """
        Loads the custom dataset (PDFs) and applies OCR to get text.
        Returns: pd.DataFrame with columns ['filename', 'text', 'label']
        """
        data = []
        files = [f for f in os.listdir(self.data_dir) if f.endswith('.pdf')]
        
        print(f"Loading and processing {len(files)} files from {self.data_dir}...")
        
        for f in tqdm(files):
            label = "Invoice" if "invoice" in f.lower() else "Notice"
            path = os.path.join(self.data_dir, f)
            
            # Apply OCR
            # Note: For speed in this demo, we might only process the first page
            ocr_result = self.ocr.process_pdf(path)
            
            if isinstance(ocr_result, list) and len(ocr_result) > 0:
                text = " ".join([page['text'] for page in ocr_result])
                data.append({
                    "filename": f,
                    "text": text,
                    "label": label
                })
            else:
                print(f"Failed to process {f}")
                
        return pd.DataFrame(data)

    def save_processed_data(self, df, save_path="data/processed_text.csv"):
        df.to_csv(save_path, index=False)
        print(f"Saved processed data to {save_path}")
