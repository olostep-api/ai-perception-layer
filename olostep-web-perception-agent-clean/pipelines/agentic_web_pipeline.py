"""Agentic web perception pipeline with iterative scraping and parser use."""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Dict, List, Optional

import logging

from agents.tools import OlostepTool
from agents.web_agent import WebPerceptionAgent
from services.olostep_client import PARSERS
from utils.parser import normalize_agent_output
from utils.perception import compress_results, estimate_tokens, filter_results, token_guard_payload


@dataclass
class AgenticWebResult:
    """Structured result for agentic web pipeline."""

    query: str
    summary: str
    items: List[Dict[str, Any]]
    rationale: str
    raw_agent_output: str


def _extract_links(search_result: Dict[str, Any]) -> List[str]:
    links = []
    for item in search_result.get("items", []):
        url = item.get("url")
        if url:
            links.append(url)
    return links


def run_agentic_web_pipeline(
    query: str,
    tool: Optional[OlostepTool] = None,
    agent: Optional[WebPerceptionAgent] = None,
    max_initial_urls: int = 5,
) -> AgenticWebResult:
    """Agentic flow:

    1) Search query.
    2) Scrape found URLs.
    3) Ask agent if more URLs should be scraped or if a parser should be used.
    4) Perform additional scrapes and parser runs.
    5) Summarize combined results.
    """
    tool = tool or OlostepTool()
    agent = agent or WebPerceptionAgent()

    search_result = tool.olostep_search(query)
    logging.info("Search results fetched: %s", len(search_result.get("items", [])))
    urls = _extract_links(search_result)[:max_initial_urls]

    scrapes: List[Dict[str, Any]] = []
    for url in urls:
        scrapes.append(tool.olostep_scrape(url))
    logging.info("Initial scrapes completed: %s", len(scrapes))

    planner_data = {
        "query": query,
        "search_result": search_result,
        "scrapes": scrapes,
        "available_parsers": list(PARSERS.values()),
    }
    plan_instruction = (
        "You are a web research planner. Based on the data, decide if more URLs should be scraped "
        "or if a specific parser should be used. "
        "Return JSON with keys: additional_urls (list of urls) and parser_actions "
        "(list of objects with url and parser_id)."
    )
    plan_result = agent.request_json(plan_instruction, planner_data)
    plan = plan_result.parsed or {"additional_urls": [], "parser_actions": []}

    for url in plan.get("additional_urls", []):
        if isinstance(url, str):
            scrapes.append(tool.olostep_scrape(url))

    for action in plan.get("parser_actions", []):
        if not isinstance(action, dict):
            continue
        url = action.get("url")
        parser_id = action.get("parser_id")
        if url and parser_id:
            scrapes.append(tool.olostep_scrape(url, formats=["json"], parser_id=parser_id))

    combined_items: List[Dict[str, Any]] = []
    combined_items.extend(search_result.get("items", []))
    for scrape in scrapes:
        combined_items.extend(scrape.get("items", []))

    filtered = filter_results(combined_items, max_items=5)
    logging.info("Filtered items: %s", len(filtered))
    compressed = compress_results(filtered)
    before_size = len(json.dumps(filtered, ensure_ascii=True))
    after_size = len(json.dumps(compressed, ensure_ascii=True))
    logging.info("Size before compression: %s chars", before_size)
    logging.info("Size after compression: %s chars", after_size)

    guarded = token_guard_payload(compressed)
    token_est = estimate_tokens(json.dumps(guarded, ensure_ascii=True))
    logging.info("Estimated tokens sent to LLM: %s", token_est)

    final_data = {"query": query, "items": guarded}
    final = agent.summarize_with_data(query, final_data, role="web perception analyst")
    if not final.parsed:
        logging.warning("LLM output invalid, retrying with top 2 items.")
        retry = token_guard_payload(guarded[:2] if isinstance(guarded, list) else guarded)
        final = agent.summarize_with_data(query, {"query": query, "items": retry}, role="web perception analyst")
    if not final.parsed:
        logging.warning("LLM failed twice, using rule-based fallback.")
        final = agent.summarize_with_data(query, {"items": guarded}, role="rule-based summarizer")
    normalized = normalize_agent_output(final.raw_output, final.parsed)

    return AgenticWebResult(
        query=query,
        summary=normalized["summary"],
        items=normalized["items"],
        rationale=normalized["rationale"],
        raw_agent_output=final.raw_output,
    )
