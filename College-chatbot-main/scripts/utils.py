"""Shared helpers for indexing and crawling: text extraction, hashing,
chunking and simple sitemap/robots helpers.
"""
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import hashlib
from pathlib import Path
import re
import requests
from urllib import robotparser


def hash_id(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def extract_text(html: str):
    soup = BeautifulSoup(html, "html.parser")
    for s in soup(["script", "style", "noscript"]):
        s.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    texts = []
    for el in soup.find_all(text=True):
        if el.parent.name in ["script", "style", "noscript"]:
            continue
        txt = el.strip()
        if txt:
            texts.append(txt)
    return title, "\n".join(texts)


def chunk_text(text: str, size: int = 1500):
    if not text:
        return []
    text = text.strip()
    if len(text) <= size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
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


def should_crawl(url: str, user_agent: str = 'college-chatbot', deny_on_missing: bool = False) -> bool:
    p = urlparse(url)
    robots_url = f"{p.scheme}://{p.netloc}/robots.txt"
    try:
        rp = robotparser.RobotFileParser()
        rp.set_url(robots_url)
        rp.read()
        # RobotFileParser returns False for disallowed, True for allowed
        return rp.can_fetch(user_agent, url)
    except Exception:
        # If robots can't be fetched, follow policy: deny_on_missing -> deny, else allow
        return not deny_on_missing


def fetch_sitemap_urls(start_url: str):
    p = urlparse(start_url)
    sitemap_url = f"{p.scheme}://{p.netloc}/sitemap.xml"
    try:
        r = requests.get(sitemap_url, timeout=8)
        if r.status_code != 200:
            return []
        # crude extraction of URLs
        urls = re.findall(r"https?://[\w\-._~:/?#[\]@!$&'()*+,;=%]+", r.text)
        return list(dict.fromkeys(urls))
    except Exception:
        return []
