# College Chatbot

Quickstart
1. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` if you want cloud generation. Adjust `DOCS_PATH`, `EMBED_MODEL`, `CHAT_MODEL` as needed.
2. Index your site:

	 Crawl remote site (polite):
	 ```powershell
	 python scripts/index_site_from_url.py --start-url https://web.mitsgwalior.in/ --out data/docs.jsonl --max-pages 200 --delay 0.2
	 ```

	 Index local markdown/text files:
	 ```powershell
	 python scripts/index_site.py --content ./content --out ./data/docs.jsonl
	 ```

	 Optional: compute embeddings during indexing (offline):
	 ```powershell
	 python scripts/index_site_from_url.py --start-url https://web.mitsgwalior.in/ --out data/docs.jsonl --embed
	 python scripts/index_site.py --content ./content --out data/docs.jsonl --embed
	 ```

3. Start backend (it will compute embeddings for any docs that lack them):

	 ```powershell
	 cd backend
	 python -m venv .venv; .\.venv\Scripts\Activate.ps1
	 pip install -r requirements.txt
	 uvicorn app.main:app --host 0.0.0.0 --port 8000
	 ```

4. Quick demo frontend (no build): open `frontend/demo.html` in a browser while the backend is running (dev servers usually proxy `/api` to backend; for full cross-origin use, set `ALLOWED_ORIGINS` env or run frontend from same host).

Notes
- JSONL schema: each line is a JSON object with the following canonical shape:

	{
		"id": "<unique id>",
		"text": "<page text chunk>",
		"metadata": {"url": "<absolute url>", "title": "<title>", "chunk_index": 0},
		"embedding": [ ... ]  # optional, saved when computed
	}

- Embeddings: by default the backend computes embeddings locally (sentence-transformers) and persists them to `DOCS_PATH`. You can also compute embeddings during indexing with the `--embed` flag.

- Privacy & cost: embeddings are local by default (no cloud cost). LLM generation uses the OpenAI API when `OPENAI_API_KEY` is set and will send prompts (including retrieved context) to OpenAI — this may incur cost and has privacy implications. To avoid cloud calls, leave `OPENAI_API_KEY` unset and the backend will return sources instead of calling the LLM. To switch to a local LLM, replace the generation code in `backend/app/main.py`.

Troubleshooting
- FAISS install: `faiss-cpu` wheels are not available on every platform. If `faiss` fails to import, the backend will run but without vector search. On Windows, consider using WSL or a Linux container for best compatibility.
- Long pages: indexers split long pages into chunks (default `CHUNK_SIZE=1500` chars). Tune this via env or CLI flags.
- Robots and politeness: the crawler respects `robots.txt` by default. Use `--deny-on-robots-missing` to deny crawling when `robots.txt` cannot be fetched. Use `--delay` to be polite.

Files of interest
- `backend/app/main.py`: retrieval-enabled backend (loads `DOCS_PATH`, computes/persists embeddings, builds FAISS index if available, serves `/api/chat`).
- `scripts/index_site_from_url.py`: crawler with sitemap support, robots respect, chunking, optional offline embedding.
- `scripts/index_site.py`: local directory indexer with chunking and optional embedding.
- `scripts/utils.py`: shared helpers (text extraction, chunking, hashing, robots/sitemap helpers).
- `frontend/ChatWidget.jsx` and `frontend/demo.html`: frontend widget and demo page.
- `docker-compose.yml`: mounts `./data` and passes env vars; set `OPENAI_API_KEY` in your environment or in a `.env` file for the container.

If you'd like, I can:
- Add an `--embed` incremental mode that only embeds new records (faster re-indexing).
- Add more advanced chunking (token-aware) and prompt templates.
- Add a test suite for the indexers and backend (using `pytest`).
