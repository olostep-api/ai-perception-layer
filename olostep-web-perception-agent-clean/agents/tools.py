"""Tool wrappers used by LangChain agents."""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from services.olostep_client import OlostepClient, pretty_json

logger = logging.getLogger(__name__)


class OlostepTool:
    """Thin wrapper for Olostep search used by agents."""

    def __init__(self, client: Optional[OlostepClient] = None) -> None:
        self.client = client or OlostepClient()

    def olostep_search(self, query: str) -> Dict[str, Any]:
        """Search using Olostep and return a structured dict."""
        response = self.client.search(query)
        payload = response.to_dict()
        logger.info("Olostep tool call", extra={"query": query, "response": pretty_json(payload)})
        return payload

    def olostep_scrape(
        self,
        url: str,
        formats: Optional[list[str]] = None,
        parser_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Scrape a URL using Olostep."""
        response = self.client.scrape(url, formats=formats, parser_id=parser_id)
        payload = response.to_dict()
        logger.info(
            "Olostep scrape call",
            extra={"url": url, "formats": formats, "parser": parser_id, "response": pretty_json(payload)},
        )
        return payload
