"""Test semantic search locally"""
import json
import numpy as np
import google.generativeai as genai
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment
env_path = Path('.env')
load_dotenv(dotenv_path=env_path)
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=GEMINI_API_KEY)

print("Loading documents...")
docs = []
with open('../data/docs.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            docs.append(json.loads(line))

print(f"Loaded {len(docs)} documents")
print(f"First doc has embedding: {'embedding' in docs[0]}")
if 'embedding' in docs[0]:
    print(f"Embedding dimension: {len(docs[0]['embedding'])}")

# Test query
query = "Who is the Vice Chancellor?"
print(f"\nQuery: {query}")

print("Computing query embedding...")
result = genai.embed_content(
    model="models/text-embedding-004",
    content=query,
    task_type="retrieval_query"
)
query_emb = np.array(result['embedding'])
print(f"Query embedding dimension: {len(query_emb)}")

# Simple cosine similarity search
print("\nSearching...")
doc_embs = np.array([doc['embedding'] for doc in docs])
query_norm = query_emb / (np.linalg.norm(query_emb) + 1e-12)
doc_norms = doc_embs / (np.linalg.norm(doc_embs, axis=1, keepdims=True) + 1e-12)
similarities = np.dot(doc_norms, query_norm)

# Get top 5
top_indices = np.argsort(similarities)[::-1][:5]

print("\nTop 5 results:")
for i, idx in enumerate(top_indices):
    doc = docs[idx]
    score = similarities[idx]
    print(f"\n{i+1}. Score: {score:.4f}")
    print(f"   URL: {doc.get('metadata', {}).get('url', 'N/A')}")
    print(f"   Text: {doc['text'][:150]}...")
