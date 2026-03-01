import pandas as pd
from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import os

def get_collection():
    base_dir = Path(__file__).parent    
    df = pd.read_json(f"{base_dir}/qs_university_embeddings.json")
    
    # ids as strings (chroma expects string ids)
    ids = df.index.astype(str).tolist()
    
    # phrases / documents
    phrases = df["phrase"].astype(str).tolist()
    
    # embeddings (already lists of floats in your df)
    embeddings = df["embedding"].tolist()    
        
    chroma_client = chromadb.Client()
    collection = chroma_client.get_or_create_collection(
        name = "univ_rankings",
        embedding_function = OpenAIEmbeddingFunction(
            api_key = "any value",
            model_name="text-embedding-3-small",
            api_base='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1',
            default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')}
    ))
    
    collection.add(
        embeddings=embeddings,
        documents=phrases,
        ids=ids,
    )
    return collection

if __name__ == "__main__":
    base_dir = Path(__file__).parent.parent
    from dotenv import load_dotenv
    load_dotenv(base_dir / ".env")
    load_dotenv(base_dir / ".secrets")
    collection = get_collection()
    print("✅ Collection created and populated with university ranking embeddings")    