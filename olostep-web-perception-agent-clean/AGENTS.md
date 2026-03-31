# AGENTS

## Purpose
This file guides future AI agents contributing to this repository.

## Quick Start
1. Create a virtual environment and install dependencies:
   - `python -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -r requirements.txt`
2. Set env vars:
   - Copy `.env.example` to `.env` and set keys.
3. Run the demo:
   - `python examples/run_demo.py`
4. Run tests:
   - `pytest`

## Coding Standards
- Use Python 3.10+ typing and docstrings for all public functions.
- Keep functions small and composable.
- Prefer dependency injection for external services.
- Do not hardcode API keys or secrets.
- Favor deterministic mocks for tests.

## Extending Tools
- Add new tools in `agents/tools.py`.
- Create new service clients in `services/`.
- Update agents in `agents/web_agent.py` to register new tools.

## Architecture Notes
- `services/` encapsulates external APIs.
- `agents/` contains LangChain orchestration.
- `pipelines/` defines end-to-end flows.
- `utils/` provides parsing and helpers.

## Safety
- Handle API failures gracefully.
- Avoid raw scraping in production examples; prefer Olostep structured output.
