from __future__ import annotations

from duckduckgo_search import DDGS
from pydantic_settings import BaseSettings

from .core import Tool


class Settings(BaseSettings):
    deepl_api_key: str | None = None
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"


S = Settings(_env_file=".env", _env_file_encoding="utf-8")


def translate(args):
    text = args.get("text", "hola")
    target = args.get("target", "EN-US")
    if S.deepl_api_key:
        import deepl

        tr = deepl.Translator(S.deepl_api_key)
        res = tr.translate_text(text, target_lang=target)
        return {"translated": res.text}
    elif S.openai_api_key:
        import httpx

        headers = {"Authorization": f"Bearer {S.openai_api_key}"}
        payload = {
            "model": S.openai_model,
            "messages": [{"role": "user", "content": f"Translate to {target}: {text}"}],
        }
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=30,
        )
        r.raise_for_status()
        return {"translated": r.json()["choices"][0]["message"]["content"]}
    return {"translated": text}


def search(args):
    q = args.get("q", "")
    with DDGS() as ddgs:
        results = list(ddgs.text(q, max_results=5))
    return {"results": results}


def summarize(args):
    # Use OpenAI if available
    if S.openai_api_key:
        import httpx

        headers = {"Authorization": f"Bearer {S.openai_api_key}"}
        payload = {
            "model": S.openai_model,
            "messages": [
                {"role": "user", "content": f"Summarize: {args.get('text', '')}"}
            ],
        }
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=30,
        )
        r.raise_for_status()
        return {"summary": r.json()["choices"][0]["message"]["content"]}
    return {"summary": args.get("text", "")[:400]}


TOOLS = {
    "translate": Tool("translate", "Translate via DeepL or OpenAI", translate),
    "search": Tool("search", "DuckDuckGo search", search),
    "summarize": Tool("summarize", "Summarize via OpenAI", summarize),
}
