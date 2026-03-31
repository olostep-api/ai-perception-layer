"""Tests for Olostep web perception agent pipeline."""
from __future__ import annotations

from agents.web_agent import AgentResult
from pipelines.job_pipeline import run_job_pipeline
from services.olostep_client import OlostepClient
from utils.parser import normalize_agent_output


class StubAgent:
    """Stub agent to avoid live LLM calls in tests."""

    def run(self, query: str) -> AgentResult:
        return AgentResult(
            raw_output='{"summary": "Found 2 jobs", "items": [{"title": "SE"}], "rationale": "Used Olostep"}',
            parsed={"summary": "Found 2 jobs", "items": [{"title": "SE"}], "rationale": "Used Olostep"},
        )


def test_olostep_mock_search() -> None:
    client = OlostepClient(api_key=None)
    resp = client.search("Find software engineering jobs in Berlin")
    assert resp.items
    assert resp.source in {"olostep_mock", "olostep_api_error"}


def test_parser_normalizes() -> None:
    parsed = {"summary": "Hi", "items": [{"title": "A"}], "rationale": "Because"}
    normalized = normalize_agent_output("", parsed)
    assert normalized["summary"] == "Hi"
    assert normalized["items"]


def test_pipeline_with_stub_agent() -> None:
    result = run_job_pipeline("Find jobs", agent=StubAgent())
    assert result.items
    assert result.summary
