"""Optional LLM / API hook for Classical Telugu word disambiguation (with seamless offline fallback)."""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

import requests

from db.database import LexiconDatabase


def enrich_word_via_llm(
    db: LexiconDatabase,
    word: str,
    poem_context: str,
) -> Optional[Dict[str, Any]]:
    """Query a user-configured OpenAI-compatible chat endpoint for Telugu morphological analysis.

    Returns None gracefully if LLM enrichment is disabled, unconfigured, or offline.
    """
    enabled = db.get_setting("llm_enabled", "0") == "1"
    endpoint = db.get_setting("llm_endpoint", "").strip()
    api_key = db.get_setting("llm_api_key", "").strip()
    model = db.get_setting("llm_model", "gpt-4o-mini").strip()

    if not enabled or not endpoint or not api_key:
        return None

    prompt = (
        "You are a Classical Telugu (గ్రాంథిక తెలుగు) grammarian. "
        f"Analyze the Telugu word '{word}' in the poetic context:\n{poem_context}\n\n"
        "Respond ONLY with a valid JSON object using Telugu values for keys: "
        '{"root": "", "meaning": "", "pos": "నామవాచకము|సర్వనామము|విశేషణము|క్రియ|అవ్యయము", '
        '"etymology": "తత్సమము|తద్భవము|దేశ్యము|అన్యదేశ్యము|గ్రామ్యము", '
        '"gender": "పుంలింగము|స్త్రీలింగము|నపుంసకలింగము|మహద్వాచకము|అమహద్వాచకము|వర్తించదు", '
        '"tense": "భూతకాలము|వర్తమానకాలము|భవిష్యత్కాలము|తద్ధర్మార్థకము|వర్తించదు", '
        '"number": "ఏకవచనము|బహువచనము", '
        '"vibhakti": "ప్రథమా విభక్తి|ద్వితీయా విభక్తి|తృతీయా విభక్తి|చతుర్థీ విభక్తి|పంచమీ విభక్తి|షష్ఠీ విభక్తి|సప్తమీ విభక్తి|సంబోధనా ప్రథమా విభక్తి|—", '
        '"sandhi_split": "", "sandhi_rule": "", "padabandham": ""}'
    )

    try:
        resp = requests.post(
            endpoint,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            },
            timeout=15,
        )
        if resp.status_code != 200:
            return None
        content = resp.json()["choices"][0]["message"]["content"].strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        parsed = json.loads(content)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None
