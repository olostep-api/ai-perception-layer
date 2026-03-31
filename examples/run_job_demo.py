"""Run a demo query through the pipeline."""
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

from pipelines.job_pipeline import run_job_pipeline


logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))


def main() -> None:
    query = os.getenv("DEMO_QUERY", "Find software engineering jobs in Berlin")
    result = run_job_pipeline(query)

    print("Query:", result.query)
    print("Summary:", result.summary)
    print("Rationale:", result.rationale)
    print("Items:")
    print(json.dumps(result.items, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
