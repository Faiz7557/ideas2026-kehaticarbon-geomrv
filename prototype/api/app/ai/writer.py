"""AI writer: OpenAI when configured, template otherwise (TRD §8). Hourly cap + in-memory cache."""

import hashlib
import json
import os
import time
from collections import deque

import httpx

from app.ai.facts import template
from app.ai.rules import RULES_EN, RULES_ID

_calls: deque[float] = deque()
_cache: dict[str, str] = {}
SCHEMA = {"name": "brief", "strict": True, "schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"], "additionalProperties": False}}


def _cap_ok() -> bool:
    cap = int(os.environ.get("OPENAI_HOURLY_CAP", "300"))
    now = time.time()
    while _calls and now - _calls[0] > 3600:
        _calls.popleft()
    return len(_calls) < cap


def complete(facts: dict, lang: str) -> str:
    key = os.environ["OPENAI_API_KEY"]
    model = os.environ.get("OPENAI_MODEL", "gpt-6-luna")
    body = {"model": model, "response_format": {"type": "json_schema", "json_schema": SCHEMA},
            "messages": [{"role": "system", "content": RULES_ID if lang == "id" else RULES_EN},
                         {"role": "user", "content": "FAKTA/FACTS: " + json.dumps(facts, ensure_ascii=False, default=str)}]}
    r = httpx.post("https://api.openai.com/v1/chat/completions", json=body, timeout=25, headers={"Authorization": f"Bearer {key}"})
    r.raise_for_status()
    return json.loads(r.json()["choices"][0]["message"]["content"])["text"]


def write(kind: str, facts: dict, lang: str, cache_key: str) -> tuple[str, str]:
    ck = hashlib.sha1(f"{kind}|{cache_key}|{lang}".encode()).hexdigest()
    if ck in _cache:
        return _cache[ck], "openai"
    if os.environ.get("OPENAI_API_KEY") and _cap_ok():
        try:
            _calls.append(time.time())
            text = complete(facts, lang)
            _cache[ck] = text
            return text, "openai"
        except Exception:  # noqa: BLE001 - any failure (timeout, quota, schema) falls back to the template
            pass
    return template(kind, facts, lang), "template"
