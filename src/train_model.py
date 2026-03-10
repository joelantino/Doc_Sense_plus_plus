import pandas as pd
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.classification.model import DocumentClassifier

def main():
    dataset_path = "data/training/dataset.csv"
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        return
    
    print(f"Loading dataset from {dataset_path}...")
    df = pd.read_csv(dataset_path)
    
    clf = DocumentClassifier()
    clf.train(df)
    clf.save_model()
    
    print("Training complete and model saved.")

if __name__ == "__main__":
    main()
