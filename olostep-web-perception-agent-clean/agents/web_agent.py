"""LangChain agent that uses Olostep for web perception."""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.tools import OlostepTool
from utils.perception import compress_results, estimate_tokens, filter_results, token_guard_payload


logger = logging.getLogger(__name__)
load_dotenv()


@dataclass
class AgentResult:
    """Structured result returned by the agent."""

    raw_output: str
    parsed: Optional[Dict[str, Any]] = None


class WebPerceptionAgent:
    """Agent that decides when to call Olostep and outputs structured JSON."""

    def __init__(self, temperature: float = 0.2, model: Optional[str] = None, tool: Optional[OlostepTool] = None) -> None:
        self.temperature = temperature
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.tool = tool or OlostepTool()

        self._llm = self._build_llm()

    def _build_llm(self) -> ChatOpenAI:
        """Create the OpenAI chat model."""
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OPENAI_API_KEY not set; agent will still run but may fail at runtime.")
        return ChatOpenAI(model=self.model, temperature=self.temperature)

    def run(self, query: str) -> AgentResult:
        """Run the agent and return structured output.

        The agent is instructed to return JSON for downstream parsing.
        """
        tool_result = self.tool.olostep_search(query)
        items = tool_result.get("items", [])
        logger.info("Results fetched: %s", len(items))
        filtered = filter_results(items, max_items=5)
        compressed = compress_results(filtered)
        before_size = len(json.dumps(filtered, ensure_ascii=True))
        after_size = len(json.dumps(compressed, ensure_ascii=True))
        logger.info("Size before compression: %s chars", before_size)
        logger.info("Size after compression: %s chars", after_size)

        system_instruction = (
            "You are a web perception agent. You already have structured web data from Olostep. "
            "Return final output as JSON with keys: summary, items, rationale. "
            "summary should be a short paragraph. items should be a list of key results. "
            "Use the Olostep data as the single source of truth."
        )
        prompt = (
            f"{system_instruction}\n"
            f"User query: {query}\n"
            f"Olostep data: {json.dumps(compressed, ensure_ascii=True)}"
        )
        try:
            raw = self._llm.invoke(prompt).content
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM call failed; using fallback summarizer. Error: %s", exc)
            raw = self._fallback_response(query, {"items": compressed})
        parsed = self._try_parse_json(raw)
        return AgentResult(raw_output=raw, parsed=parsed)

    def summarize_with_data(self, query: str, data: Any, role: str = "analyst") -> AgentResult:
        """Summarize structured data with fallback handling."""
        guarded = token_guard_payload(data)
        token_est = estimate_tokens(json.dumps(guarded, ensure_ascii=True))
        logger.info("Estimated tokens for LLM call: %s", token_est)
        system_instruction = (
            f"You are a {role}. Return JSON with keys: summary, items, rationale. "
            "summary should be a short paragraph. items should be a list of key results. "
            "Use the provided data as the single source of truth."
        )
        prompt = (
            f"{system_instruction}\n"
            f"User query: {query}\n"
            f"Data: {json.dumps(guarded, ensure_ascii=True)}"
        )
        try:
            raw = self._llm.invoke(prompt).content
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM call failed; using fallback summarizer. Error: %s", exc)
            raw = self._fallback_response(query, {"items": guarded})
        parsed = self._try_parse_json(raw)
        return AgentResult(raw_output=raw, parsed=parsed)

    def request_json(self, instruction: str, data: Any) -> AgentResult:
        """Request a JSON-only response for a custom instruction."""
        guarded = token_guard_payload(data)
        token_est = estimate_tokens(json.dumps(guarded, ensure_ascii=True))
        logger.info("Estimated tokens for LLM call: %s", token_est)
        prompt = (
            f"{instruction}\n"
            "Return only valid JSON.\n"
            f"Data: {json.dumps(guarded, ensure_ascii=True)}"
        )
        try:
            raw = self._llm.invoke(prompt).content
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM call failed; using empty JSON. Error: %s", exc)
            raw = "{}"
        parsed = self._try_parse_json(raw)
        return AgentResult(raw_output=raw, parsed=parsed)

    @staticmethod
    def _fallback_response(query: str, tool_result: Dict[str, Any]) -> str:
        items = tool_result.get("items", [])
        summary = f"Returned {len(items)} structured results for: {query}."
        rationale = "Fallback summarizer used due to LLM connectivity issues."
        payload = {"summary": summary, "items": items, "rationale": rationale}
        return json.dumps(payload, ensure_ascii=True)

    @staticmethod
    def _try_parse_json(raw: str) -> Optional[Dict[str, Any]]:
        """Attempt to parse JSON output."""
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            cleaned = WebPerceptionAgent._strip_code_fences(raw)
            try:
                return json.loads(cleaned)
            except json.JSONDecodeError:
                logger.warning("Failed to parse LLM output as JSON. Raw output: %s", raw)
                return None

    @staticmethod
    def _strip_code_fences(text: str) -> str:
        """Remove ```json ... ``` fences if present."""
        stripped = text.strip()
        if stripped.startswith("```"):
            stripped = stripped.lstrip("`")
            stripped = stripped.split("\n", 1)[1] if "\n" in stripped else ""
        if stripped.endswith("```"):
            stripped = stripped[: -3]
        return stripped.strip()
