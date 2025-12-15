# Research Agent (LangChain)

LangChain-based agent exposed as an OpenAI-compatible `/v1/chat/completions` API. It chooses among direct answering, Wikipedia, Semantic Scholar, or web search (SerpAPI) and always synthesizes the final reply.

## Setup
```bash
cd /home/tgrytnes/projects/research-agent
cp .env.example .env  # fill API keys + base model info
docker build -t research-agent:latest .
docker run -d --name research-agent -p 8000:8000 --env-file .env research-agent:latest
```

## Environment
- Base LLM (Mistral recommended): set `MISTRAL_API_KEY=<your-key>` (or `OPENAI_API_KEY`), `MODEL_NAME=mistral-large-latest` (or another Mistral model). If no base URL is set, the service will default to `https://api.mistral.ai/v1` when a Mistral key is present.
- `SERPAPI_API_KEY` (web search)
- `SEMANTIC_SCHOLAR_API_KEY` (research lookups)
- `PORT` (optional, default 8000)
- Optional provider keys (placeholders for future tools): `DEEPL_API_KEY`, `OPENWEATHERMAP_API_KEY`, `MISTRAL_API_KEY`, `WOLFRAMALPHA_APPID`, `TAVILY_API_KEY`, `GROQ_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`

## Open WebUI integration
- Add OpenAI-compatible provider:
  - Endpoint: `http://<host>:8000/v1`
  - API Key: use the same as `.env` if enforced, otherwise any placeholder
  - Model name: `research-agent`
- No pipelines or UI changes required.

## Test prompts
- Direct reasoning: “Prove that sqrt(2) is irrational.” (no retrieval)
- Wikipedia-style fact: “When was the Eiffel Tower completed?”
- Semantic Scholar: “Key findings of the 2018 BERT paper?”
- Web search (current): “Who won the latest Formula 1 race?”
