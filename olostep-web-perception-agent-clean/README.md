# Olostep: Web Perception Layer for AI Agents

## 🚀 Project Overview
Olostep provides a **web perception layer** for AI agents, replacing brittle scraping with reliable, structured web data. Instead of parsing unpredictable HTML, agents query Olostep and receive normalized, schema-like results that are easy to reason over.

This repository demonstrates a production-grade, beginner-friendly pipeline where a LangChain agent calls Olostep, interprets the structured response with an LLM, and returns clean insights.

## 🧠 Architecture
```
User Query
   |
   v
LangChain Agent
   | decides when to call tools
   v
Olostep Tool Wrapper
   |
   v
Olostep Client (API or Mock)
   |
   v
Structured Results
   |
   v
LLM Reasoning + Parsing
   |
   v
Clean Insights (JSON)
```

## ⚙️ How It Works
1. User submits a query like "Find software engineering jobs in Berlin".
2. The LangChain agent decides to call `olostep_search`.
3. Olostep returns structured results (title, company, location, etc.).
4. The LLM summarizes and produces a JSON response.
5. The pipeline normalizes the output and returns a clean result.
6. Tool calls are logged to help evaluate agent decisions.

## 🔥 Demo
Run the demo:
```
python examples/run_demo.py
```

Example output:
```json
{
  "summary": "Two Berlin software engineering roles match the query with competitive compensation ranges.",
  "items": [
    {
      "title": "Senior Software Engineer, Backend",
      "company": "OrbitScale",
      "location": "Berlin, Germany",
      "salary_range": "€75k-€95k"
    },
    {
      "title": "Full-Stack Engineer",
      "company": "CloudNova",
      "location": "Berlin, Germany",
      "salary_range": "€65k-€85k"
    }
  ],
  "rationale": "Olostep provided structured listings which were summarized directly."
}
```

### Bonus Use Case: Airbnb Search
Set:
```
DEMO_QUERY=Find Airbnb stays in Berlin under $150 per night
```
The mock Olostep client returns structured stay listings with price, rating, and amenities.

## 🧩 Integration (LangChain)
The agent registers the Olostep tool in `agents/web_agent.py`:
- Tool name: `olostep_search`
- Tool output: JSON with `query`, `items`, `source`, `latency_ms`

You can plug the same tool into your own agents by importing `OlostepTool` from `agents/tools.py` and registering it as a LangChain `Tool`.

## 📊 Before vs After (Raw Scraping vs Olostep)
| Aspect | Raw Scraping | Olostep Web Perception |
|---|---|---|
| Data Shape | Unpredictable HTML | Structured JSON |
| Reliability | Breaks on DOM changes | Stable schemas |
| Agent Effort | Heavy parsing logic | Minimal parsing |
| Error Handling | Fragile | Controlled fallbacks |
| Time-to-Insight | Slow | Fast |

## 🛠 Setup Instructions
1. Create and activate a virtual environment:
   - `python -m venv .venv`
   - `source .venv/bin/activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Configure environment:
   - Copy `.env.example` to `.env` and set keys.
4. Run the demo:
   - `python examples/run_demo.py`

## ✅ Repository Structure
```
├── agents/
│   ├── web_agent.py
│   └── tools.py
├── services/
│   └── olostep_client.py
├── pipelines/
│   └── job_pipeline.py
├── examples/
│   └── run_demo.py
├── utils/
│   └── parser.py
├── tests/
│   └── test_agent.py
├── .env.example
├── requirements.txt
├── README.md
├── AGENTS.md
└── setup.py
```

## Notes
- If `OLOSTEP_API_KEY` is not set, the client returns deterministic mock data.
- If `OPENAI_API_KEY` is missing, the agent will attempt to run but will fail at runtime.
