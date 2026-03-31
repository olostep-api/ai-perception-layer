"""Filtering, compression, and token-guard utilities."""
from __future__ import annotations

import json
import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def estimate_tokens(text: str) -> int:
    """Rough token estimate used for guarding prompt size."""
    return max(1, len(text) // 4)


def filter_results(results: List[Dict[str, Any]], max_items: int = 5) -> List[Dict[str, Any]]:
    """Filter to top items and keep only key fields.

    Keeps: title, price, rating, description.
    """
    filtered: List[Dict[str, Any]] = []
    for item in results[:max_items]:
        title = item.get("title") or item.get("name") or ""
        price = item.get("price") or item.get("price_usd") or item.get("price_per_night") or ""
        rating = item.get("rating") or item.get("stars") or ""
        description = item.get("description") or item.get("summary") or ""

        filtered.append(
            {
                "title": str(title),
                "price": str(price),
                "rating": str(rating),
                "description": str(description),
            }
        )
    return filtered


def _truncate(text: str, max_len: int) -> str:
    return text if len(text) <= max_len else text[: max_len - 3] + "..."


def compress_results(results: List[Dict[str, Any]], max_len: int = 240) -> List[Dict[str, Any]]:
    """Compress items by truncating text fields and removing noise."""
    compressed: List[Dict[str, Any]] = []
    for item in results:
        title = _truncate(str(item.get("title", "")), max_len)
        price = _truncate(str(item.get("price", "")), 64)
        rating = _truncate(str(item.get("rating", "")), 64)
        description = _truncate(str(item.get("description", "")), max_len)
        summary = description or title
        compressed.append(
            {
                "title": title,
                "price": price,
                "rating": rating,
                "summary": summary,
            }
        )
    return compressed


def token_guard_payload(payload: Any, max_tokens: int = 100000) -> Any:
    """Ensure payload stays under token budget by trimming items."""
    text = json.dumps(payload, ensure_ascii=True)
    tokens = estimate_tokens(text)
    if tokens <= max_tokens:
        return payload

    logger.warning("Token guard triggered: %s tokens", tokens)
    if isinstance(payload, list):
        return payload[:2]
    return payload
