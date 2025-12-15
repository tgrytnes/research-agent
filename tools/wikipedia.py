from langchain_community.utilities import WikipediaAPIWrapper


def lookup(query: str) -> str:
    """Fetch a short summary from Wikipedia."""
    wrapper = WikipediaAPIWrapper(lang="en", top_k_results=2, doc_content_chars_max=1200)
    try:
        return wrapper.run(query)
    except Exception as exc:  # noqa: BLE001
        return f"Wikipedia lookup failed: {exc}"
