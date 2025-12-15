import os

from langchain_community.utilities import SerpAPIWrapper


def search(query: str) -> str:
    """Perform a web search for current or non-canonical info."""
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Web search skipped: missing SERPAPI_API_KEY."
    try:
        wrapper = SerpAPIWrapper(serpapi_api_key=api_key)
        results = wrapper.results(query)
    except Exception as exc:  # noqa: BLE001
        return f"Web search failed: {exc}"

    if not results:
        return "Web search returned no results."

    top = results.get("organic_results") or []
    summaries = []
    for item in top[:3]:
        title = item.get("title")
        link = item.get("link")
        snippet = item.get("snippet") or item.get("rich_snippet")
        if title or snippet or link:
            summaries.append(
                " | ".join(
                    part
                    for part in [title, snippet, f"Link: {link}" if link else None]
                    if part
                )
            )
    return "\n".join(summaries) if summaries else "Web search returned no usable results."
