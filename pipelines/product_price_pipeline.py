"""Pipeline: search products then scrape Amazon product pages for prices."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import json
import logging

from agents.tools import OlostepTool
from utils.parser import normalize_agent_output
from agents.web_agent import WebPerceptionAgent
from services.olostep_client import PARSERS
from utils.perception import compress_results, estimate_tokens, filter_results, token_guard_payload

AMAZON_FORMATS = ["json"]
AMAZON_PARSER_ID = PARSERS["amazon_product"]


@dataclass
class ProductPriceResult:
    """Structured result for product price comparison."""

    query: str
    products: List[Dict[str, Any]]
    raw_agent_output: str
    summary: str
    rationale: str


def run_product_price_pipeline(
    query: str,
    tool: Optional[OlostepTool] = None,
    agent: Optional[WebPerceptionAgent] = None,
    max_products: int = 5,
) -> ProductPriceResult:
    """Search Amazon products and compare prices.

    Steps:
    1. Use Olostep search to find product links.
    2. Scrape each product with the Amazon parser.
    3. Use the LLM to summarize and compare.
    """
    tool = tool or OlostepTool()
    agent = agent or WebPerceptionAgent()

    search = tool.olostep_search(query)
    links = search.get("items", [])[:max_products]
    scraped: List[Dict[str, Any]] = []

    for link in links:
        url = link.get("url")
        if not url:
            continue
        scraped.append(tool.olostep_scrape(url, AMAZON_FORMATS, parser_id=AMAZON_PARSER_ID))

    combined_items: List[Dict[str, Any]] = []
    for scrape in scraped:
        combined_items.extend(scrape.get("items", []))

    filtered = filter_results(combined_items, max_items=5)
    compressed = compress_results(filtered)
    before_size = len(json.dumps(filtered, ensure_ascii=True))
    after_size = len(json.dumps(compressed, ensure_ascii=True))
    logging.info("Size before compression: %s chars", before_size)
    logging.info("Size after compression: %s chars", after_size)

    guarded = token_guard_payload(compressed)
    token_est = estimate_tokens(json.dumps(guarded, ensure_ascii=True))
    logging.info("Estimated tokens sent to LLM: %s", token_est)

    agent_result = agent.summarize_with_data(query, {"items": guarded}, role="pricing analyst")
    if not agent_result.parsed:
        logging.warning("LLM output invalid, retrying with top 2 items.")
        retry = token_guard_payload(guarded[:2] if isinstance(guarded, list) else guarded)
        agent_result = agent.summarize_with_data(query, {"items": retry}, role="pricing analyst")
    if not agent_result.parsed:
        logging.warning("LLM failed twice, using rule-based fallback.")
        agent_result = agent.summarize_with_data(query, {"items": guarded}, role="rule-based summarizer")
    normalized = normalize_agent_output(agent_result.raw_output, agent_result.parsed)

    return ProductPriceResult(
        query=query,
        products=normalized["items"],
        raw_agent_output=agent_result.raw_output,
        summary=normalized["summary"],
        rationale=normalized["rationale"],
    )
