"""Olostep API integration layer (mockable)."""
from __future__ import annotations

import json
import logging
import os
import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests


PARSERS = {
    "google_search": "@olostep/google-search",
    "amazon_product": "@olostep/amazon-it-product",
    "extract_emails": "@olostep/extract-emails",
    "extract_calendars": "@olostep/extract-calendars",
    "extract_socials": "@olostep/extract-socials",
}


@dataclass
class OlostepResponse:
    """Structured response returned by Olostep."""

    query: str
    items: List[Dict[str, Any]]
    source: str
    latency_ms: int

    def to_dict(self) -> Dict[str, Any]:
        """Convert response to a serializable dict."""
        return {
            "query": self.query,
            "items": self.items,
            "source": self.source,
            "latency_ms": self.latency_ms,
        }


class OlostepClient:
    """Client for interacting with the Olostep API.

    If no API key is present, the client returns a deterministic mock response.
    """

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, timeout_s: int = 20) -> None:
        self.api_key = api_key or os.getenv("OLOSTEP_API_KEY")
        self.base_url = base_url or os.getenv("OLOSTEP_BASE_URL", "https://api.olostep.com/v1")
        self.timeout_s = timeout_s

    def search(self, query: str) -> OlostepResponse:
        """Perform a structured web search via Olostep (/searches)."""
        start = time.time()
        if not self.api_key:
            return self._mock_search(query, start)

        try:
            resp = requests.post(
                f"{self.base_url}/searches",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"query": query},
                timeout=self.timeout_s,
            )
            resp.raise_for_status()
            payload = resp.json()
            result = payload.get("result", {})
            items = result.get("links", [])
            latency_ms = int((time.time() - start) * 1000)
            return OlostepResponse(query=query, items=items, source="olostep_api", latency_ms=latency_ms)
        except requests.RequestException as e:
            logging.exception("Olostep API request failed for query: %s \n Error: %s", query, e)
            return self._mock_search(query, start, source="olostep_api_error")

    def scrape(
        self,
        url: str,
        formats: Optional[List[str]] = None,
        parser_id: Optional[str] = None,
    ) -> OlostepResponse:
        """Scrape a URL using Olostep (/scrapes)."""
        start = time.time()
        if not self.api_key:
            return self._mock_scrape(url, start, parser_id=parser_id)

        try:
            effective_formats = formats or (["json"] if parser_id else ["markdown", "html"])
            if parser_id is None and "json" in effective_formats:
                effective_formats = ["markdown", "html"]
            payload = {
                "formats": effective_formats,
                "url_to_scrape": url,
            }
            if parser_id:
                payload["parser"] = {"id": parser_id}

            resp = requests.post(
                f"{self.base_url}/scrapes",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=self.timeout_s,
            )
            try:
                resp.raise_for_status()
            except requests.HTTPError as http_err:
                logging.error("Olostep scrape HTTP error: %s | Body: %s", http_err, resp.text)
                raise

            payload = resp.json()
            result = payload.get("result", {}) if isinstance(payload, dict) else {}
            result = self._strip_raw_fields(result)
            items = [result] if result else []
            latency_ms = int((time.time() - start) * 1000)
            return OlostepResponse(query=url, items=items, source="olostep_api", latency_ms=latency_ms)
        except requests.RequestException as e:
            logging.exception("Olostep scrape failed for url: %s \n Error: %s", url, e)
            return self._mock_scrape(url, start, parser_id=parser_id, source="olostep_api_error")

    def _mock_search(self, query: str, start: float, source: str = "olostep_mock") -> OlostepResponse:
        """Deterministic mock response for demos/tests."""
        random.seed(hash(query) % 10_000)
        items: List[Dict[str, Any]] = []

        q = query.lower()
        if "airbnb" in q or "stay" in q or "apartment" in q:
            items = [
                {
                    "title": "Cozy Loft in Kreuzberg",
                    "price_per_night": 142,
                    "rating": 4.8,
                    "reviews": 215,
                    "url": "https://example.com/airbnb/kreuzberg-loft",
                    "amenities": ["wifi", "kitchen", "washer"],
                },
                {
                    "title": "Modern Studio near Mitte",
                    "price_per_night": 128,
                    "rating": 4.7,
                    "reviews": 180,
                    "url": "https://example.com/airbnb/mitte-studio",
                    "amenities": ["wifi", "workspace"],
                },
            ]
        elif "laptop" in q or "amazon" in q or "notebook" in q:
            items = [
                {
                    "title": "Acer Aspire 5 15.6\"",
                    "price_usd": 699,
                    "rating": 4.6,
                    "reviews": 3200,
                    "url": "https://example.com/amazon/acer-aspire-5",
                    "highlights": ["Intel i5", "16GB RAM", "512GB SSD"],
                },
                {
                    "title": "Lenovo IdeaPad 5 14\"",
                    "price_usd": 749,
                    "rating": 4.5,
                    "reviews": 2100,
                    "url": "https://example.com/amazon/lenovo-ideapad-5",
                    "highlights": ["Ryzen 7", "16GB RAM", "1TB SSD"],
                },
            ]
        else:
            items = [
                {
                    "title": "Senior Software Engineer, Backend",
                    "company": "OrbitScale",
                    "location": "Berlin, Germany",
                    "salary_range": "€75k-€95k",
                    "url": "https://example.com/jobs/orbitscale-backend",
                    "requirements": ["Python", "Distributed Systems", "PostgreSQL"],
                },
                {
                    "title": "Full-Stack Engineer",
                    "company": "CloudNova",
                    "location": "Berlin, Germany",
                    "salary_range": "€65k-€85k",
                    "url": "https://example.com/jobs/cloudnova-fullstack",
                    "requirements": ["TypeScript", "React", "Node.js"],
                },
            ]

        latency_ms = int((time.time() - start) * 1000)
        return OlostepResponse(query=query, items=items, source=source, latency_ms=latency_ms)

    def _mock_scrape(
        self,
        url: str,
        start: float,
        parser_id: Optional[str] = None,
        source: str = "olostep_mock",
    ) -> OlostepResponse:
        """Deterministic mock scrape response for demos/tests."""
        items: List[Dict[str, Any]] = []
        if "amazon" in url.lower() or (parser_id and "amazon" in parser_id):
            items = [
                {
                    "title": "Acer Aspire 5 15.6\"",
                    "price_usd": 699,
                    "rating": 4.6,
                    "reviews": 3200,
                    "url": url,
                }
            ]
        latency_ms = int((time.time() - start) * 1000)
        return OlostepResponse(query=url, items=items, source=source, latency_ms=latency_ms)

    @staticmethod
    def _strip_raw_fields(result: Dict[str, Any]) -> Dict[str, Any]:
        """Remove raw HTML/text fields to keep structured JSON only."""
        banned = {
            "html_content",
            "markdown_content",
            "text_content",
            "json_content",
            "screenshot_hosted_url",
            "html_hosted_url",
            "markdown_hosted_url",
            "json_hosted_url",
            "text_hosted_url",
        }
        return {k: v for k, v in result.items() if k not in banned}


def pretty_json(data: Dict[str, Any]) -> str:
    """Render dict as pretty JSON for logging."""
    return json.dumps(data, indent=2, ensure_ascii=True)
