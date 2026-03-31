"""Run the Amazon price comparison pipeline."""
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

from pipelines.product_price_pipeline import run_product_price_pipeline


def main() -> None:
    query = os.getenv("DEMO_QUERY", "Best laptops under 1000 USD on Amazon")
    result = run_product_price_pipeline(query)

    print("Query:", result.query)
    print("Summary:", result.summary)
    print("Rationale:", result.rationale)
    print("Products:")
    print(json.dumps(result.products, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
