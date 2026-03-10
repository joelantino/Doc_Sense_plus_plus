from src.classification.model import DocumentClassifier
import pandas as pd
import os

def main():
    # 1. Load Data
    data_dir = "data/custom_dataset"
    if not os.path.exists(data_dir):
        print(f"Error: {data_dir} does not exist. Run data generator first.")
        return

    csv_path = "data/processed_text.csv"
    if os.path.exists(csv_path):
        print(f"Loading from pre-processed CSV: {csv_path}")
        df = pd.read_csv(csv_path)
    else:
        # Fallback to Loader
        try:
            from src.classification.loader import DatasetLoader
            loader = DatasetLoader(data_dir=data_dir)
            print("Loading dataset from PDFs...")
            df = loader.load_custom_dataset()
        except ImportError as e:
            print(f"Error loading dataset loader: {e}. Ensure dependencies are installed.")
            return
    
    if df.empty:
        print("Error: No data loaded.")
        return
        
    print(f"Dataset loaded: {len(df)} samples.")
    print(df['label'].value_counts())
    
    # 2. Save processed text mostly for debug/verification
    loader.save_processed_data(df)
    
    # 3. Train Model
    classifier = DocumentClassifier()
    classifier.train(df)
    
    # 4. Save Model
    classifier.save_model()
    
    # 5. Test Inference
    print("\n--- Inference Test ---")
    test_text = "INVOICE Total Amount $500.00 Date: 2024-01-01 Vendor: TechCorp"
    pred, proba = classifier.predict(test_text)
    print(f"Text: {test_text}")
    print(f"Prediction: {pred} ({proba:.2f})")
    
    test_text_2 = "OFFICIAL NOTICE: Holiday Schedule Change"
    pred_2, proba_2 = classifier.predict(test_text_2)
    print(f"Text: {test_text_2}")
    print(f"Prediction: {pred_2} ({proba_2:.2f})")

if __name__ == "__main__":
    main()
