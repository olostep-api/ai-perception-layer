"""Streamlit UI for the Olostep web perception demos."""
from __future__ import annotations

import os
from typing import Any, Dict, List

import streamlit as st
from dotenv import load_dotenv

from pipelines.agentic_web_pipeline import run_agentic_web_pipeline
from pipelines.job_pipeline import run_job_pipeline
from pipelines.product_price_pipeline import run_product_price_pipeline

load_dotenv()


DEFAULT_JOB_QUERY = os.getenv("JOB_DEMO_QUERY", "Find software engineering jobs in Berlin")
DEFAULT_AGENTIC_QUERY = os.getenv("AGENTIC_DEMO_QUERY", "What are the top 5 most popular programming languages in 2024 according to GitHub?")
DEFAULT_PRICE_QUERY = os.getenv("PRICE_DEMO_QUERY", "Best laptops under 1000 USD on Amazon")


def _render_items(items: List[Dict[str, Any]]) -> None:
    if not items:
        st.info("No items returned.")
        return
    st.json(items)


def _render_result(
    title: str,
    summary: str,
    rationale: str,
    items: List[Dict[str, Any]],
    raw_output: str,
) -> None:
    st.subheader(title)
    st.markdown("**Summary**")
    st.markdown(summary)
    st.markdown("**Rationale**")
    st.markdown(rationale)
    with st.expander("Raw LLM Output", expanded=False):
        st.text_area("Raw Output", value=raw_output, height=240)
    _render_items(items)


def main() -> None:
    """Render the Streamlit UI."""
    st.set_page_config(page_title="Olostep Web Perception", layout="wide")
    st.title("Olostep Web Perception Demos")
    st.caption("Run the job, agentic web, and product price pipelines from a single UI.")

    with st.sidebar:
        st.header("Controls")
        pipeline = st.selectbox(
            "Pipeline",
            [
                "Job Search",
                "Agentic Web",
                "Product Price",
                "Run All",
            ],
        )
        if pipeline == "Job Search":
            query = st.text_input("Query", value=DEFAULT_JOB_QUERY)
            max_initial_urls = None
            max_products = None
        elif pipeline == "Agentic Web":
            query = st.text_input("Query", value=DEFAULT_AGENTIC_QUERY)
            max_initial_urls = st.slider("Max initial URLs", 1, 10, 5)
            max_products = None
        elif pipeline == "Product Price":
            query = st.text_input("Query", value=DEFAULT_PRICE_QUERY)
            max_products = st.slider("Max products", 1, 10, 5)
            max_initial_urls = None
        else:
            query = ""
            max_initial_urls = st.slider("Max initial URLs (agentic)", 1, 10, 5)
            max_products = st.slider("Max products (price)", 1, 10, 5)

        run_clicked = st.button("Run")

    if not run_clicked:
        st.info("Choose a pipeline and click Run.")
        return

    try:
        if pipeline == "Job Search":
            with st.spinner("Running job pipeline..."):
                result = run_job_pipeline(query)
            _render_result("Job Pipeline", result.summary, result.rationale, result.items, result.raw_agent_output)

        elif pipeline == "Agentic Web":
            with st.spinner("Running agentic web pipeline..."):
                result = run_agentic_web_pipeline(query, max_initial_urls=max_initial_urls or 5)
            _render_result("Agentic Web Pipeline", result.summary, result.rationale, result.items, result.raw_agent_output)

        elif pipeline == "Product Price":
            with st.spinner("Running product price pipeline..."):
                result = run_product_price_pipeline(query, max_products=max_products or 5)
            _render_result("Product Price Pipeline", result.summary, result.rationale, result.products, result.raw_agent_output)

        else:
            col1, col2, col3 = st.columns(3)
            with st.spinner("Running all pipelines..."):
                job_result = run_job_pipeline(DEFAULT_JOB_QUERY)
                agentic_result = run_agentic_web_pipeline(DEFAULT_AGENTIC_QUERY, max_initial_urls=max_initial_urls or 5)
                price_result = run_product_price_pipeline(DEFAULT_PRICE_QUERY, max_products=max_products or 5)

            with col1:
                _render_result(
                    "Job Pipeline",
                    job_result.summary,
                    job_result.rationale,
                    job_result.items,
                    job_result.raw_agent_output,
                )
            with col2:
                _render_result(
                    "Agentic Web Pipeline",
                    agentic_result.summary,
                    agentic_result.rationale,
                    agentic_result.items,
                    agentic_result.raw_agent_output,
                )
            with col3:
                _render_result(
                    "Product Price Pipeline",
                    price_result.summary,
                    price_result.rationale,
                    price_result.products,
                    price_result.raw_agent_output,
                )

    except Exception as exc:  # noqa: BLE001
        st.error(f"Pipeline failed: {exc}")


if __name__ == "__main__":
    main()
