from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import openai
try:
    import google.generativeai as genai
except ImportError:
    genai = None
from pathlib import Path
import json
import numpy as np
try:
    import faiss
except Exception:
    faiss = None
import re
import hashlib
from typing import List

# Load .env from backend directory (parent of app/)
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
# Unified environment variables with backward compatibility
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DOCS_PATH = os.getenv("DOCS_PATH") or os.getenv("DATA_PATH") or "../data/docs.jsonl"
EMBED_MODEL = os.getenv("EMBED_MODEL") or os.getenv("EMBEDDING_MODEL") or "all-MiniLM-L6-v2"
CHAT_MODEL = os.getenv("CHAT_MODEL") or os.getenv("OPENAI_MODEL") or "gpt-3.5-turbo"
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "models/gemini-2.0-flash"
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1500"))

# Initialize Gemini if API key is available
if GEMINI_API_KEY and genai:
    genai.configure(api_key=GEMINI_API_KEY)

app = FastAPI(title="College Chatbot Backend with Retrieval")

# CORS: allow origins from env or all
from fastapi.middleware.cors import CORSMiddleware
_allowed = os.getenv("ALLOWED_ORIGINS", "*")
if _allowed == "*":
    origins = ["*"]
else:
    origins = [o.strip() for o in _allowed.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: List = []


def hash_id(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def chunk_text(text: str, size: int = CHUNK_SIZE):
    """Chunk text into pieces of at most `size` characters. Prefer splitting
    at paragraph or sentence boundaries when possible."""
    if not text:
        return []
    text = text.strip()
    if len(text) <= size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        # try to backtrack to a newline or sentence end
        back = text.rfind('\n', start, end)
        if back == -1:
            back = max(text.rfind('. ', start, end), text.rfind('? ', start, end), text.rfind('! ', start, end))
        if back != -1 and back > start:
            cut = back + 1
        else:
            cut = end
        chunks.append(text[start:cut].strip())
        start = cut
    return chunks


def load_docs(path: str):
    p = Path(path)
    docs = []
    if not p.exists():
        return docs
    with p.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                docs.append(rec)
            except Exception:
                continue

    # chunk long documents into multiple records for better retrieval
    out = []
    for d in docs:
        text = d.get("text", "")
        metadata = d.get("metadata", {}) or {}
        # if already chunked (has chunk_index) then keep as-is
        if metadata.get("chunk_index") is not None:
            out.append(d)
            continue
        chunks = chunk_text(text)
        if len(chunks) == 1:
            out.append(d)
        else:
            url = metadata.get("url") or d.get("id")
            for i, c in enumerate(chunks):
                rec = {
                    "id": f"{d.get('id')}_chunk{i}",
                    "text": c,
                    "metadata": {**metadata, "url": url, "title": metadata.get("title"), "chunk_index": i}
                }
                out.append(rec)
    return out


def save_docs(path: str, docs):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as fh:
        for r in docs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def build_embeddings_if_missing(docs, model_name=EMBED_MODEL):
    # find which docs lack embeddings
    need = [i for i, d in enumerate(docs) if not d.get("embedding")]
    if not need:
        # All docs have embeddings - just return them
        embs = [np.array(d["embedding"], dtype=np.float32) for d in docs]
        return np.vstack(embs) if embs else np.array([], dtype=np.float32)
    
    # Some docs missing embeddings - but we can't compute them here
    # Return existing embeddings only
    print(f"Warning: {len(need)} documents missing embeddings - returning partial embeddings")
    existing_embs = [np.array(d["embedding"], dtype=np.float32) for d in docs if d.get("embedding")]
    return np.vstack(existing_embs) if existing_embs else np.array([], dtype=np.float32)


def build_faiss_index(embs: np.ndarray):
    if embs.size == 0:
        return None
    if faiss is None:
        return None
    # normalize vectors for cosine similarity with IndexFlatIP
    norms = np.linalg.norm(embs, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    embs_norm = embs / norms
    dim = embs_norm.shape[1]
    try:
        index = faiss.IndexFlatIP(dim)
        index.add(embs_norm.astype(np.float32))
        return index
    except Exception:
        # fallback: try IndexFlatL2
        try:
            index = faiss.IndexFlatL2(dim)
            index.add(embs.astype(np.float32))
            return index
        except Exception:
            return None


def find_urls(text: str):
    urls = re.findall(r"https?://[\w\-._~:/?#[\]@!$&'()*+,;=%]+", text)
    return urls


# Load docs and build index at startup
DOCS: list = []
EMBS = None
FAISS_INDEX = None


def initialize():
    global DOCS, EMBS, FAISS_INDEX
    print("=== INITIALIZING CHATBOT ===")
    print(f"Loading docs from: {DOCS_PATH}")
    DOCS = load_docs(DOCS_PATH)
    print(f"✅ Loaded {len(DOCS)} documents")
    if not DOCS:
        print("⚠ No documents found!")
        return
    
    print("Building embeddings matrix...")
    EMBS = build_embeddings_if_missing(DOCS, model_name=EMBED_MODEL)
    print(f"✅ Embeddings shape: {EMBS.shape if EMBS is not None and EMBS.size > 0 else 'Empty'}")
    
    if EMBS is not None and EMBS.size > 0:
        print("Building FAISS index...")
        FAISS_INDEX = build_faiss_index(EMBS)
        print(f"✅ FAISS Index: {type(FAISS_INDEX)}")
    
    # persist any new embeddings to disk so future restarts reuse them
    try:
        save_docs(DOCS_PATH, DOCS)
        print("✅ Saved any new embeddings to disk")
    except Exception as e:
        print(f"⚠ Could not save embeddings: {e}")
    
    print("=== INITIALIZATION COMPLETE ===\n")


@app.on_event("startup")
def startup_event():
    initialize()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    if not req.message:
        raise HTTPException(status_code=400, detail="message required")

    # retrieval - using simple cosine similarity instead of FAISS for compatibility
    sources = []
    if EMBS is not None and EMBS.size > 0:
        try:
            # Use Gemini for query embedding (matches document embeddings)
            if GEMINI_API_KEY and genai:
                result = genai.embed_content(
                    model="models/text-embedding-004",
                    content=req.message,
                    task_type="retrieval_query"
                )
                qvec = np.array(result['embedding'])
                
                # Normalize and compute cosine similarity
                qvec_norm = qvec / (np.linalg.norm(qvec) + 1e-12)
                doc_norms = EMBS / (np.linalg.norm(EMBS, axis=1, keepdims=True) + 1e-12)
                similarities = np.dot(doc_norms, qvec_norm)
                
                # Get top 5 results
                top_indices = np.argsort(similarities)[::-1][:5]
                
                for idx in top_indices:
                    if idx < 0 or idx >= len(DOCS):
                        continue
                    doc = DOCS[int(idx)]
                    score = float(similarities[idx])
                    sources.append({
                        "id": doc.get("id"),
                        "title": doc.get("metadata", {}).get("title") if doc.get("metadata") else None,
                        "url": doc.get("metadata", {}).get("url") if doc.get("metadata") else None,
                        "score": score,
                        "snippet": doc.get("text", "")[:1000]
                    })
            else:
                # No Gemini API available
                pass
        except Exception as e:
            # if retrieval fails, continue without sources
            print(f"Retrieval error: {e}")
            sources = []

    # build prompt with top sources (use snippet already prepared)
    system_prompt = "You are a helpful assistant for Madhav Institute of Technology and Science (MITS) Gwalior. Use ONLY the provided context sources to answer questions accurately. If the context doesn't contain the answer, say so. Always cite the source URLs when providing information."
    user_prompt = req.message
    context_text = "\n\n".join([f"Source {i+1} ({s.get('url')}):\n{s.get('snippet', '')}" for i, s in enumerate(sources)]) if sources else ""
    messages = [{"role": "system", "content": system_prompt}]
    if context_text:
        messages.append({"role": "system", "content": f"Available Context from MITS Website:\n{context_text}"})
    else:
        messages.append({"role": "system", "content": "No specific context available. Answer based on general knowledge about MITS Gwalior."})
    messages.append({"role": "user", "content": user_prompt})

    # Try OpenAI first, then Gemini, then fallback to simple response
    if OPENAI_API_KEY:
        openai.api_key = OPENAI_API_KEY
        try:
            resp = openai.ChatCompletion.create(
                model=CHAT_MODEL,
                messages=messages,
                max_tokens=512,
                temperature=0.2,
            )
            text = resp.choices[0].message.get("content") if resp.choices else ""
            actions = []
            urls = find_urls(text)
            for u in urls:
                actions.append({"type": "navigate", "url": u})
            return {"reply": text, "actions": actions, "sources": sources}
        except Exception as e:
            # OpenAI failed, try Gemini
            pass
    
    # Try Gemini API as fallback
    if GEMINI_API_KEY and genai:
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            # Build prompt from messages
            prompt_parts = []
            for msg in messages:
                role = msg.get("role", "")
                content = msg.get("content", "")
                if role == "system":
                    prompt_parts.append(f"System: {content}")
                elif role == "user":
                    prompt_parts.append(f"User: {content}")
            
            full_prompt = "\n\n".join(prompt_parts)
            response = model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    max_output_tokens=512,
                )
            )
            text = response.text if response and hasattr(response, 'text') else ""
            actions = []
            urls = find_urls(text)
            for u in urls:
                actions.append({"type": "navigate", "url": u})
            return {"reply": text, "actions": actions, "sources": sources}
        except Exception as e:
            # Gemini also failed, continue to fallback
            pass
    
    # No API available - return simple response with sources
    reply = "No AI API key configured (tried OpenAI and Gemini). Here are the top sources I found."
    if sources:
        reply += "\n\nTop results:\n"
        for i, s in enumerate(sources[:3], 1):
            title = s.get('title') or 'Untitled'
            url = s.get('url') or ''
            snippet = s.get('snippet', '')[:200]
            reply += f"\n{i}. {title}\n{url}\n{snippet}...\n"
    return {"reply": reply, "actions": [], "sources": sources}


@app.post("/chat")
async def chat(req: ChatRequest):
    # backward-compatible alias
    return await api_chat(req)

