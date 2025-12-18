"""Compute embeddings for all documents in docs.jsonl"""
from sentence_transformers import SentenceTransformer
import json
from pathlib import Path

print("🔄 Computing embeddings for MITS data...")
print("\n1. Loading embedding model...")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("✅ Model loaded: all-MiniLM-L6-v2")

docs_path = Path('../data/docs.jsonl')
print(f"\n2. Reading documents from: {docs_path}")

docs = []
with open(docs_path, 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            docs.append(json.loads(line))

print(f"✅ Loaded {len(docs)} documents")

print("\n3. Computing embeddings...")
count = 0
for i, doc in enumerate(docs):
    if i % 10 == 0:
        print(f"   Progress: {i}/{len(docs)} documents")
    
    if 'embedding' not in doc:
        vec = model.encode([doc['text']], convert_to_numpy=True)[0]
        doc['embedding'] = vec.tolist()
        count += 1

print(f"✅ Computed {count} new embeddings")

print("\n4. Saving back to file...")
with open(docs_path, 'w', encoding='utf-8') as f:
    for doc in docs:
        f.write(json.dumps(doc, ensure_ascii=False) + '\n')

print("✅ Done! Embeddings saved to docs.jsonl")
print(f"\n📊 Summary:")
print(f"   Total documents: {len(docs)}")
print(f"   Embedding dimension: {len(docs[0]['embedding'])}")
print(f"   Ready for semantic search! 🎉")
