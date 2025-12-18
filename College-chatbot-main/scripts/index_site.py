"""Simple indexer that reads local `.md`/`.txt` files and emits a
`data/docs.jsonl` file with records for a lightweight document store.

This is intentionally small and dependency free so you can adapt it to
your preferred vector indexer later.
"""
from pathlib import Path
import json
from sentence_transformers import SentenceTransformer
from .utils import hash_id, chunk_text


def index_docs(content_dir: Path, out_file: Path, embed: bool = False, embed_model: str = 'all-MiniLM-L6-v2'):
    files = list(content_dir.glob("**/*.*"))
    out_file.parent.mkdir(parents=True, exist_ok=True)
    embed_model_obj = SentenceTransformer(embed_model) if embed else None
    with out_file.open("w", encoding="utf-8") as fh:
        for p in files:
            if p.suffix.lower() not in {".md", ".txt", ".html"}:
                continue
            text = p.read_text(encoding="utf-8")
            chunks = chunk_text(text)
            for i, c in enumerate(chunks):
                rec = {"id": f"{hash_id(str(p))}_chunk{i}", "text": c, "metadata": {"path": str(p), "chunk_index": i}}
                if embed and embed_model_obj is not None:
                    try:
                        vec = embed_model_obj.encode([c], convert_to_numpy=True)[0]
                        rec["embedding"] = vec.tolist()
                    except Exception:
                        pass
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--content", default="./content", help="Content folder to index")
    p.add_argument("--out", default="../data/docs.jsonl", help="Output JSONL path")
    p.add_argument("--embed", action="store_true", help="Compute embeddings during indexing (may be slow)")
    p.add_argument("--embed-model", default="all-MiniLM-L6-v2", help="Embedding model name for sentence-transformers")
    args = p.parse_args()

    content_dir = Path(args.content)
    out_file = Path(args.out)
    if not content_dir.exists():
        print("Content folder does not exist:", content_dir)
    else:
        index_docs(content_dir, out_file, embed=args.embed, embed_model=args.embed_model)
        print("Wrote:", out_file)
