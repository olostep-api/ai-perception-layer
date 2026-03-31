"""Parsing utilities for agent output."""
from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional


logger = logging.getLogger(__name__)

DEFAULT_OUTPUT: Dict[str, Any] = {
    "summary": "No structured output available.",
    "items": [],
    "rationale": "The agent did not return valid JSON.",
}


def normalize_agent_output(raw_output: str, parsed: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Normalize agent output into a consistent schema.

    Args:
        raw_output: Raw LLM string output.
        parsed: Parsed JSON (if available).

    Returns:
        Dict with keys: summary, items, rationale.
    """
    if not parsed:
        logger.warning("normalize_agent_output: missing or invalid JSON. Raw output: %s", raw_output)
        return DEFAULT_OUTPUT

    summary = parsed.get("summary") or DEFAULT_OUTPUT["summary"]
    items = parsed.get("items") or DEFAULT_OUTPUT["items"]
    rationale = parsed.get("rationale") or DEFAULT_OUTPUT["rationale"]

    if isinstance(items, str):
        try:
            items = json.loads(items)
        except json.JSONDecodeError:
            items = DEFAULT_OUTPUT["items"]

    if not isinstance(items, list):
        items = DEFAULT_OUTPUT["items"]

    return {
        "summary": str(summary),
        "items": items,
        "rationale": str(rationale),
    }
