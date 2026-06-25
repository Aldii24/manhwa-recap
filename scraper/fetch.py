#!/usr/bin/env python3
"""Best-effort fetcher for novel synopsis / chapter text.

Webnovel and NovelUpdates sit behind Cloudflare, so a plain request often fails. This
helper tries `cloudscraper` first, then falls back to `requests`, and extracts the main
readable text with BeautifulSoup. It is the MANUAL fallback: the primary discovery path
is Claude's own web tools. When this is blocked, paste the chapter text into
content/<title>/source/ yourself and Claude will work from that.

Usage:
    python fetch.py "https://www.novelupdates.com/series/some-title/" \
        -o ../content/some-title/source/synopsis.txt
"""
import argparse
import sys
from pathlib import Path

try:
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit("Missing dependency. Run: pip install -r requirements.txt")

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def get_html(url: str) -> str:
    try:
        import cloudscraper
        scraper = cloudscraper.create_scraper(
            browser={"browser": "chrome", "platform": "windows", "mobile": False}
        )
        resp = scraper.get(url, timeout=30)
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        print(f"[warn] cloudscraper failed ({e}); trying plain requests", file=sys.stderr)

    import requests
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    resp.raise_for_status()
    return resp.text


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()
    # Prefer the largest <article> / main content block; else fall back to body text.
    candidates = soup.find_all(["article", "main", "div"])
    best = max(candidates, key=lambda t: len(t.get_text(" ", strip=True)), default=soup.body)
    target = best or soup
    lines = [ln.strip() for ln in target.get_text("\n").splitlines()]
    return "\n".join(ln for ln in lines if ln)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("-o", "--out", type=Path, help="write text here (default: stdout)")
    args = ap.parse_args()

    text = extract_text(get_html(args.url))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote {args.out} ({len(text)} chars)")
    else:
        print(text)


if __name__ == "__main__":
    main()
