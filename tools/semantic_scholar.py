import os
from typing import List

import requests


API_URL = "https://api.semanticscholar.org/graph/v1/paper/search"


def _format_paper(paper: dict) -> str:
    authors: List[str] = [a.get("name", "") for a in paper.get("authors", []) if a.get("name")]
    parts = [
        paper.get("title", "Untitled"),
        f"({paper.get('year', 'n.d.')})",
        f"Authors: {', '.join(authors) if authors else 'n/a'}",
    ]
    url = paper.get("url") or paper.get("abstractUrl")
    if url:
        parts.append(f"Link: {url}")
    abstract = paper.get("abstract")
    if abstract:
        parts.append(f"Abstract: {abstract[:500]}{'...' if len(abstract) > 500 else ''}")
    return " | ".join(parts)


def lookup(query: str) -> str:
    """Search Semantic Scholar for research-focused queries."""
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
    if not api_key:
        return "Semantic Scholar lookup skipped: missing SEMANTIC_SCHOLAR_API_KEY."

    params = {
        "query": query,
        "limit": 3,
        "fields": "title,year,authors,url,abstract",
    }
    headers = {"x-api-key": api_key}
    try:
        resp = requests.get(API_URL, params=params, headers=headers, timeout=20)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:  # noqa: BLE001
        return f"Semantic Scholar lookup failed: {exc}"

    papers = data.get("data") or []
    if not papers:
        return "Semantic Scholar returned no results."

    return "\n".join(_format_paper(p) for p in papers)
