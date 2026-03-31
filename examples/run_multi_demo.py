"""Run multiple Olostep pipelines in one demo."""
from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

from pipelines.agentic_web_pipeline import run_agentic_web_pipeline
from pipelines.job_pipeline import run_job_pipeline
from pipelines.product_price_pipeline import run_product_price_pipeline


def _print_section(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def run_multi_demo() -> None:
    """Run job, agentic web, and product price pipelines."""
    job_query = os.getenv("JOB_DEMO_QUERY", "Find software engineering jobs in Berlin")
    agentic_query = os.getenv("AGENTIC_DEMO_QUERY", "Best laptops under 1000 USD on Amazon")
    price_query = os.getenv("PRICE_DEMO_QUERY", "Best laptops under 1000 USD on Amazon")

    _print_section("Job Pipeline")
    job_result = run_job_pipeline(job_query)
    print("Query:", job_result.query)
    print("Summary:", job_result.summary)
    print("Rationale:", job_result.rationale)
    print("Items:")
    print(json.dumps(job_result.items, indent=2, ensure_ascii=True))

    _print_section("Agentic Web Pipeline")
    agentic_result = run_agentic_web_pipeline(agentic_query)
    print("Query:", agentic_result.query)
    print("Summary:", agentic_result.summary)
    print("Rationale:", agentic_result.rationale)
    print("Items:")
    print(json.dumps(agentic_result.items, indent=2, ensure_ascii=True))

    _print_section("Product Price Pipeline")
    price_result = run_product_price_pipeline(price_query)
    print("Query:", price_result.query)
    print("Summary:", price_result.summary)
    print("Rationale:", price_result.rationale)
    print("Products:")
    print(json.dumps(price_result.products, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    run_multi_demo()
