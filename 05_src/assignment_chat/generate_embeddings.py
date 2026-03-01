import os
from dotenv import load_dotenv
import pandas as pd
from openai import OpenAI
from pathlib import Path
import json
import re

def parse_rank(value):
    if pd.isna(value):
        return None
    match = re.search(r"\d+", str(value))
    return int(match.group()) if match else None

def generate_and_store_embeddings():
    
    base_dir = Path(__file__).parent
       
    # Load CSV
    df = pd.read_csv(f"{base_dir}/QS_World_University_Rankings_2025.csv")
    
    # Select relevant columns
    df = df[df.Region == 'Americas'][["RANK_2025", "Institution_Name", "Location"]]
    
    # Build phrases
    phrases = []

    for _, row in df.iterrows():
        if pd.isna(row.RANK_2025) or pd.isna(row.Institution_Name):
            continue
    
        rank_text = str(row.RANK_2025).strip()
    
        phrases.append(
            f"Rank {rank_text} university {str(row.Institution_Name).strip()} located in {str(row.Location).strip()}"
        )
    
    api_key = os.getenv("API_GATEWAY_KEY")
    if not api_key:
        raise ValueError("API_GATEWAY_KEY not set")

    client = OpenAI(
        base_url="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
        api_key="any value",
        default_headers={"x-api-key": api_key}
    )
    
    batch_size = 50
    all_embeddings = []
    
    for i in range(0, len(phrases), batch_size):
        batch = phrases[i:i + batch_size]
    
        response = client.embeddings.create(
            input=batch,
            model="text-embedding-3-small"
        )
        all_embeddings.extend([item.embedding for item in response.data])

    # Safety check
    if len(all_embeddings) != len(phrases):
        raise RuntimeError(
            f"Mismatch: {len(phrases)} phrases vs {len(all_embeddings)} embeddings"
        )

    records = []
    
    for i in range(len(phrases)):
        raw_rank = df.iloc[i].RANK_2025
    
        records.append({
            "phrase": phrases[i],
            "embedding": all_embeddings[i],
            "rank_raw": str(raw_rank),
            "rank_numeric": parse_rank(raw_rank),
            "institution": str(df.iloc[i].Institution_Name),
            "location": str(df.iloc[i].Location)
        })

    with open(f"{base_dir}/qs_university_embeddings.json", "w") as f:
        json.dump(records, f)

    print("✅ Embeddings saved successfully")

if __name__ == "__main__":
    base_dir = Path(__file__).parent.parent
    load_dotenv(base_dir / ".env")
    load_dotenv(base_dir / ".secrets")
    generate_and_store_embeddings()