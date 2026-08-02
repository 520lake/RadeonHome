"""Optional local-Qwen task parser served by vLLM on the Radeon GPU.

The model is never allowed to command joints directly.  It can only return a
small task-plan JSON object; :mod:`radeon_home.language` and the navigation
layer remain the validation and execution boundary.
"""

from __future__ import annotations

import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

from .language import parse_instruction


DEFAULT_ENDPOINT = "http://127.0.0.1:8000/v1/chat/completions"
DEFAULT_MODEL = "Qwen/Qwen3-4B"


def local_qwen_status(endpoint: str | None = None) -> dict:
    """Report availability without treating an unavailable model as an error."""

    endpoint = endpoint or os.getenv("RADEONHOME_LLM_ENDPOINT", DEFAULT_ENDPOINT)
    models_url = endpoint.removesuffix("/chat/completions") + "/models"
    try:
        with urlopen(models_url, timeout=1.5) as response:  # noqa: S310 - local endpoint
            payload = json.loads(response.read())
        return {"available": True, "endpoint": endpoint, "models": payload.get("data", [])}
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
        return {"available": False, "endpoint": endpoint, "reason": str(error)}


def plan_with_local_qwen(instruction: str, endpoint: str | None = None) -> dict:
    """Ask local Qwen for an explanation, then validate the executable plan.

    The deterministic parser is deliberately authoritative for the current
    supported task vocabulary.  This prevents prompt injection or a malformed
    model reply from becoming robot motion.
    """

    endpoint = endpoint or os.getenv("RADEONHOME_LLM_ENDPOINT", DEFAULT_ENDPOINT)
    status = local_qwen_status(endpoint)
    if not status["available"]:
        return {
            "backend": "deterministic_fallback",
            "llm_available": False,
            "task_plan": parse_instruction(instruction).to_dict(),
            "disclosure": "Local Qwen is not running; deterministic validated parser used.",
        }
    prompt = (
        "You are a household robot task interpreter. Explain the user's request in one short "
        "sentence. Do not output robot commands, code, or safety claims. User request: " + instruction
    )
    body = json.dumps({
        "model": os.getenv("RADEONHOME_LLM_MODEL", DEFAULT_MODEL),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 96,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode()
    try:
        request = Request(endpoint, data=body, headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=30) as response:  # noqa: S310 - local endpoint
            reply = json.loads(response.read())
        explanation = reply["choices"][0]["message"]["content"].strip()
    except (URLError, TimeoutError, OSError, KeyError, IndexError, json.JSONDecodeError) as error:
        explanation = f"Local Qwen request failed; deterministic parser retained ({error})."
    return {
        "backend": "local_qwen_plus_validated_parser",
        "llm_available": True,
        "model": os.getenv("RADEONHOME_LLM_MODEL", DEFAULT_MODEL),
        "explanation": explanation,
        "task_plan": parse_instruction(instruction).to_dict(),
        "safety_boundary": "Qwen text is non-executable; the deterministic task schema and planner validate every action.",
    }
