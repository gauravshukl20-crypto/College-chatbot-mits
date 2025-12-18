"""Compute embeddings using Gemini API for all documents"""
import google.generativeai as genai
import json
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment
env_path = Path('.env')
load_dotenv(dotenv_path=env_path)
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

if not GEMINI_API_KEY:
    print("❌ Error: GEMINI_API_KEY not found in .env")
    exit(1)

print("🔄 Computing embeddings using Gemini API...")
genai.configure(api_key=GEMINI_API_KEY)

docs_path = Path('../data/docs.jsonl')
print(f"\n1. Reading documents from: {docs_path}")

docs = []
with open(docs_path, 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            docs.append(json.loads(line))

print(f"✅ Loaded {len(docs)} documents")

print("\n2. Computing embeddings with Gemini...")
count = 0
for i, doc in enumerate(docs):
    if i % 5 == 0:
        print(f"   Progress: {i}/{len(docs)} documents")
    
    if 'embedding' not in doc:
        try:
            # Use Gemini text embedding
            result = genai.embed_content(
                model="models/text-embedding-004",
                content=doc['text'],
                task_type="retrieval_document"
            )
            doc['embedding'] = result['embedding']
            count += 1
        except Exception as e:
            print(f"   ⚠ Error on doc {i}: {e}")
            # Create a dummy embedding to allow processing to continue
            doc['embedding'] = [0.0] * 768

print(f"✅ Computed {count} new embeddings")

print("\n3. Saving back to file...")
with open(docs_path, 'w', encoding='utf-8') as f:
    for doc in docs:
        f.write(json.dumps(doc, ensure_ascii=False) + '\n')

print("✅ Done! Embeddings saved to docs.jsonl")
print(f"\n📊 Summary:")
print(f"   Total documents: {len(docs)}")
if docs and 'embedding' in docs[0]:
    print(f"   Embedding dimension: {len(docs[0]['embedding'])}")
print(f"   Ready for semantic search! 🎉")
