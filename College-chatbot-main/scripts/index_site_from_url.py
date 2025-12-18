"""Crawl a website (same-domain) and index page text into `data/docs.jsonl`.

Usage example:
  python scripts/index_site_from_url.py --start-url https://web.mitsgwalior.in/ --out ../data/docs.jsonl --max-pages 200

This script performs a lightweight BFS crawl constrained to the start URL's
host. It extracts visible text using BeautifulSoup and writes one JSON object
per line with `id`, `text`, and `metadata` containing `url` and `title`.
"""
from collections import deque
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup
from pathlib import Path
import json
import time
import hashlib
import sys
sys.path.insert(0, str(Path(__file__).parent))
import utils


def crawl(start_url: str, out_file: Path, max_pages: int = 500, delay: float = 0.0, respect_robots: bool = True, use_sitemap: bool = False, deny_on_robots_missing: bool = False, embed: bool = False, embed_model: str = 'all-MiniLM-L6-v2'):
    parsed = urlparse(start_url)
    base_netloc = parsed.netloc
    seen = set()
    q = deque()
    q.append(start_url)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    # optionally seed from sitemap
    if use_sitemap:
        urls = utils.fetch_sitemap_urls(start_url)
        for u in urls:
            pu = urlparse(u)
            if pu.netloc == base_netloc:
                q.append(u)

    embed_model_obj = None
    if embed:
        try:
            from sentence_transformers import SentenceTransformer
            embed_model_obj = SentenceTransformer(embed_model)
        except ImportError:
            print("Warning: sentence-transformers not available, skipping embeddings")

    with out_file.open("w", encoding="utf-8") as fh:
        while q and len(seen) < max_pages:
            url = q.popleft()
            if url in seen:
                continue
            try:
                if respect_robots and not utils.should_crawl(url, deny_on_missing=deny_on_robots_missing):
                    seen.add(url)
                    continue
                resp = requests.get(url, timeout=10, headers={"User-Agent": "college-chatbot/1.0"})
                if resp.status_code != 200:
                    seen.add(url)
                    continue
                title, text = utils.extract_text(resp.text)
                if not text.strip():
                    seen.add(url)
                    continue

                # chunk page into smaller pieces for better retrieval
                chunks = utils.chunk_text(text)
                for i, c in enumerate(chunks):
                    rec = {"id": f"{utils.hash_id(url)}_chunk{i}", "text": c, "metadata": {"url": url, "title": title, "chunk_index": i}}
                    if embed and embed_model_obj is not None:
                        try:
                            vec = embed_model_obj.encode([c], convert_to_numpy=True)[0]
                            rec["embedding"] = vec.tolist()
                        except Exception:
                            # embedding failed for this chunk; continue without embedding
                            pass
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

                seen.add(url)

                # find same-host links
                soup = BeautifulSoup(resp.text, "html.parser")
                for a in soup.find_all("a", href=True):
                    href = a["href"].strip()
                    if href.startswith("#"):
                        continue
                    joined = urljoin(url, href)
                    p = urlparse(joined)
                    if p.scheme not in ("http", "https"):
                        continue
                    if p.netloc != base_netloc:
                        continue
                    if joined not in seen and joined not in q:
                        q.append(joined)

                if delay:
                    time.sleep(delay)
            except Exception:
                seen.add(url)
                continue


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--start-url", required=True, help="Seed URL to start crawling from")
    parser.add_argument("--out", default="../data/docs.jsonl", help="Output JSONL path")
    parser.add_argument("--max-pages", type=int, default=200, help="Maximum pages to crawl")
    parser.add_argument("--delay", type=float, default=0.0, help="Delay between requests (seconds)")
    parser.add_argument("--no-respect-robots", dest='respect_robots', action='store_false', help='Do not respect robots.txt')
    parser.add_argument("--use-sitemap", action='store_true', help='Seed crawl from sitemap.xml')
    parser.add_argument("--deny-on-robots-missing", action='store_true', help='Deny crawl if robots.txt cannot be fetched')
    parser.add_argument("--embed", action='store_true', help='Compute embeddings during crawl')
    parser.add_argument("--embed-model", default='all-MiniLM-L6-v2', help='sentence-transformers model name for embedding')
    args = parser.parse_args()

    out_path = Path(args.out)
    crawl(args.start_url, out_path, max_pages=args.max_pages, delay=args.delay, respect_robots=args.respect_robots, use_sitemap=args.use_sitemap, deny_on_robots_missing=args.deny_on_robots_missing, embed=args.embed, embed_model=args.embed_model)
    print(f"Wrote crawl output to: {out_path}")
