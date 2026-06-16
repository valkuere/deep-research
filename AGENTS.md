# AGENTS.md — Pydantic AI Deep Research Agent

## Project Purpose

A Deep Research Agent that autonomously researches complex topics using DuckDuckGo, then synthesizes findings into a structured Markdown report. Built with Pydantic AI and Gradio. The UI, error messages, and agent instructions are written in **German**.

---

## Tech Stack

| Layer        | Technology                              |
|--------------|-----------------------------------------|
| Language     | Python 3.12.10 (always, no exceptions)  |
| AI Framework | pydantic-ai >= 0.2.0                    |
| LLM Provider | OpenAI API (`gpt-4o-mini` recommended)  |
| Web Search   | duckduckgo-search >= 6.0.0              |
| Web UI       | Gradio >= 5.0, < 7.0                    |
| Config       | pydantic-settings + python-dotenv       |

---

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Then set OPENAI_API_KEY in .env
```

## Run

```bash
python main.py
# Opens at http://127.0.0.1:7860
```

---

## Project Structure

```
chatbot/
├── main.py              # Entry point: load env, validate agent, launch UI
├── config.py            # Pydantic Settings (OPENAI_API_KEY, OPENAI_MODEL)
├── requirements.txt
├── agent/
│   └── chat_agent.py    # Singleton Pydantic AI agent, deep research system prompt
├── tools/
│   └── local_tools.py   # @agent.tool_plain definitions (date, DuckDuckGo search)
├── ui/
│   └── gradio_app.py    # Gradio interface, streaming, tool visualization
└── utils/
    ├── history.py        # Chat history helpers (extract, truncate, undo)
    └── validation.py     # Input validation (max 4000 chars, non-empty)
```

---

## Research Workflow (4 Phases)

The agent strictly follows this protocol for every user request:

1. **Phase 1 – Date Context:** Calls `get_current_date` to establish a temporal reference point.
2. **Phase 2 – Planning:** Internally generates 3–5 specific search keywords covering different perspectives (e.g. for stocks: financials, news, analyst opinions, risks).
3. **Phase 3 – Iterative Research:** Calls `duckduckgo_search` once per keyword. Results are accumulated in the LLM context.
4. **Phase 4 – Synthesis:** Writes a structured Markdown report with: Executive Summary, Detailed Analysis, Critical Assessment, and Sources.

---

## Tools

| Tool name          | Location            | Description                                              |
|--------------------|---------------------|----------------------------------------------------------|
| `get_current_date` | `tools/local_tools.py` | Returns current ISO datetime for temporal context    |
| `duckduckgo_search`| `tools/local_tools.py` | Searches DuckDuckGo (top 5 results, body trimmed to 500 chars, async via `asyncio.to_thread`) |

---

## Code Conventions

- Use Python 3.12.10. Never use features from Python 3.13+.
- Use `async`/`await` for all Gradio event handlers and agent calls.
- Use Pydantic `BaseModel` and `BaseSettings` for all structured data and config.
- Add new tools as `@agent.tool_plain` functions in `tools/local_tools.py`.
- Use `agent.run_stream()` for all LLM calls — never `agent.run()` in the UI layer.
- All user-facing strings, error messages, and agent system prompts must be in **German**.
- Do not inline secrets. Read all credentials from `config.py` via `get_settings()`.
- Validate all user input through `utils/validation.py` before passing to the agent.

---

## Input Validation Rules

- Maximum input length: 4000 characters.
- Reject empty or whitespace-only input.
- Return a German error string on validation failure; return `None` if valid.

---

## Error Handling

- Catch `ModelHTTPError`, rate limit errors, and connection errors in `ui/gradio_app.py`.
- Show user-friendly German error messages in the chat UI.
- Do not expose raw exception messages or stack traces to the user.
- If DuckDuckGo returns no results, the tool returns a German fallback message; the agent answers with a disclaimer using its internal knowledge.
- DuckDuckGo errors (rate limiting, network) are caught per-tool and do not abort the research run.

---

## Environment Variables

| Variable        | Required | Default      | Description                |
|-----------------|----------|--------------|----------------------------|
| `OPENAI_API_KEY`| Yes      | —            | OpenAI API key             |
| `OPENAI_MODEL`  | No       | `gpt-4o-mini`| Model name (OpenAI format) |

Never commit `.env`. The `.gitignore` already excludes it.

---

## What Not to Do

- Do not use `agent.run()` (blocking) in the Gradio UI — always use `run_stream()`.
- Do not switch languages. All output stays in German.
- Do not change the Gradio version constraint (`>=5.0,<7.0`) without testing.
- Do not add `alwaysApply: true` rules to `.cursor/rules/` unless truly universal.
- Do not pass more than 5 results per DuckDuckGo search (context window protection).
