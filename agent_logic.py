import os
import time
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from tools import semantic_scholar, web_search, wikipedia


BASE_SYSTEM_PROMPT = """You are a selective research assistant.
- Default: answer directly; do not call tools for math, reasoning, or conceptual explanations.
- Wikipedia: stable factual background (history, geography, biographies, general facts).
- Semantic Scholar: research/academic/scientific claims, papers, or citations.
- Web search: current/time-sensitive or non-canonical info.
- Use at most one tool unless clearly justified.
- When tools are used, synthesize in your own words, include brief citations, never dump raw text.
- If confidence is low, say so."""


def build_llm() -> ChatOpenAI:
    model = os.getenv("MODEL_NAME", "mistral-large-latest")
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("MISTRAL_API_KEY")
    base_url = os.getenv("OPENAI_API_BASE") or os.getenv("MISTRAL_API_BASE")

    # Convenience: if using Mistral without an explicit base, use their OpenAI-compatible endpoint.
    if not base_url and os.getenv("MISTRAL_API_KEY") and not os.getenv("OPENAI_API_BASE"):
        base_url = "https://api.mistral.ai/v1"

    if not api_key:
        raise ValueError("Missing API key for base LLM (set OPENAI_API_KEY or MISTRAL_API_KEY).")

    return ChatOpenAI(
        model=model,
        temperature=0.2,
        api_key=api_key,
        base_url=base_url,
    )


def decide_tool(question: str) -> Optional[str]:
    """Lightweight routing heuristic."""
    q = question.lower()

    reasoning_markers = ["prove", "derive", "explain", "why", "how does", "concept", "theorem"]
    if any(marker in q for marker in reasoning_markers):
        return None

    if any(term in q for term in ["latest", "today", "current", "recent", "news", "this week", "202", "now"]):
        return "web"

    scholar_markers = ["paper", "study", "citation", "doi", "arxiv", "journal", "research", "experiment", "survey"]
    if any(marker in q for marker in scholar_markers):
        return "scholar"

    wiki_markers = ["who is", "when was", "where is", "capital", "history", "timeline", "biography", "define", "definition"]
    if any(marker in q for marker in wiki_markers):
        return "wikipedia"

    factual_markers = ["year", "born", "founded", "population", "largest", "smallest"]
    if any(marker in q for marker in factual_markers):
        return "wikipedia"

    return None


def fetch_context(tool: Optional[str], query: str) -> Optional[str]:
    if tool == "wikipedia":
        return wikipedia.lookup(query)
    if tool == "scholar":
        return semantic_scholar.lookup(query)
    if tool == "web":
        return web_search.search(query)
    return None


def run_agent(question: str) -> str:
    tool_choice = decide_tool(question)
    context = fetch_context(tool_choice, question) if tool_choice else None

    messages = [SystemMessage(content=BASE_SYSTEM_PROMPT)]
    user_content = question
    if tool_choice and context:
        user_content += f"\n\nContext ({tool_choice}):\n{context}"
    elif tool_choice and not context:
        user_content += f"\n\nContext ({tool_choice}) unavailable; answer with what you know and note uncertainty."

    messages.append(HumanMessage(content=user_content))

    llm = build_llm()
    try:
        response = llm.invoke(messages)
        return response.content
    except Exception as exc:  # noqa: BLE001
        return f"Agent failed to generate a response: {exc} | Timestamp: {int(time.time())}"
