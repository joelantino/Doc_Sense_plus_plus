from datasets import load_dataset
import pandas as pd
import os

def bootstrap_data():
    print("📥 Bootstrapping Real Document Data from Hugging Face...")
    
    # We use a manageable subset of document text
    # 'ag_news' is too generic, let's try 'scikit-learn/imdb' or something doc-like?
    # Actually, 'wikidp/rvl-cdip' has text in some versions.
    # Let's use 'financial_phrasebank' for Invoice-like sentiment or any business dataset.
    
    try:
        # Load a small set of business-related documents
        print("Fetching 'financial_phrasebank' for business context...")
        ds = load_dataset("financial_phrasebank", "sentences_allagree", split="train[:500]")
        
        # Convert to local format
        new_data = []
        for item in ds:
            # We treat these as 'Notice' or 'Business Text'
            new_data.append({
                "text": item['sentence'],
                "label": "Notice"
            })
            
        df_new = pd.DataFrame(new_data)
        
        # Merge with existing synthetic data
        train_path = "data/training/dataset.csv"
        if os.path.exists(train_path):
            df_old = pd.read_csv(train_path)
            df_combined = pd.concat([df_old, df_new], ignore_index=True)
            df_combined.to_csv(train_path, index=False)
            print(f"✅ Bootstrapped {len(new_data)} real business text samples into {train_path}")
        else:
            df_new.to_csv(train_path, index=False)
            
    except Exception as e:
        print(f"❌ Bootstrapping failed: {e}")

if __name__ == "__main__":
    bootstrap_data()
