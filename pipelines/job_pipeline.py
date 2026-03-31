"""End-to-end job search pipeline using Olostep and an LLM agent."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from agents.web_agent import WebPerceptionAgent
from utils.parser import normalize_agent_output


@dataclass
class PipelineResult:
    """Structured result returned by the pipeline."""

    query: str
    summary: str
    items: list[Dict[str, Any]]
    rationale: str
    raw_agent_output: str


def run_job_pipeline(query: str, agent: Optional[WebPerceptionAgent] = None) -> PipelineResult:
    """Run the end-to-end pipeline.

    Args:
        query: User query string.
        agent: Optional injected agent for tests.

    Returns:
        PipelineResult with normalized structured data.
    """
    agent = agent or WebPerceptionAgent()
    result = agent.run(query)
    normalized = normalize_agent_output(result.raw_output, result.parsed)

    return PipelineResult(
        query=query,
        summary=normalized["summary"],
        items=normalized["items"],
        rationale=normalized["rationale"],
        raw_agent_output=result.raw_output,
    )
