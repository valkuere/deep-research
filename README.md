# Pydantic AI Deep Research Agent

Ein autonomer **Deep Research Agent** auf Basis von **Pydantic AI** und **Gradio**. Der Agent recherchiert komplexe Themen selbstständig mit DuckDuckGo und erstellt strukturierte Markdown-Berichte – inklusive Executive Summary, Detailanalyse, kritischer Würdigung und Quellenangaben.

## Voraussetzungen

- Python **3.12.10**
- OpenAI API-Key

## Installation

```bash
cd 03-deep-research/chatbot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Konfiguration

Kopiere die Beispiel-Umgebungsdatei und trage deinen API-Key ein:

```bash
cp .env.example .env
```

In `.env`:

```
OPENAI_API_KEY=sk-dein-key-hier
OPENAI_MODEL=gpt-4o-mini
```

Das Modell lässt sich jederzeit über `OPENAI_MODEL` wechseln.

## Starten

```bash
python main.py
```

Die Gradio-Oberfläche öffnet sich im Browser (Standard: `http://127.0.0.1:7860`).

## Research-Workflow

Der Agent folgt bei jeder Anfrage strikt vier Phasen:

1. **Zeitlicher Kontext** – Ruft `get_current_date` auf
2. **Planung** – Generiert 3–5 spezifische Such-Keywords aus verschiedenen Perspektiven
3. **Iterative Recherche** – Führt für jedes Keyword eine `duckduckgo_search` durch
4. **Synthese** – Schreibt einen Markdown-Bericht mit Executive Summary, Detailanalyse, kritischer Würdigung und Quellen

## Werkzeuge

| Tool               | Beschreibung                                                  |
|--------------------|---------------------------------------------------------------|
| `get_current_date` | Gibt das aktuelle Datum und die Uhrzeit zurück                |
| `duckduckgo_search`| Web-Suche via DuckDuckGo (Top 5, async, mit Fehlerbehandlung) |

## Beispiel-Prompts

- „Analysiere die Nvidia-Aktie (NVDA) – Kennzahlen, News und Risiken."
- „Was sind die größten Risiken und Chancen von Bitcoin im Jahr 2026?"
- „Gib mir einen Überblick über die aktuellen KI-Modelle von OpenAI, Google und Anthropic."

## Projektstruktur

```
chatbot/
├── main.py              # Einstiegspunkt
├── config.py            # Umgebungsvariablen (API-Key, Modell)
├── agent/
│   └── chat_agent.py    # Pydantic-AI-Agent mit Deep-Research-System-Prompt
├── tools/
│   └── local_tools.py   # get_current_date + duckduckgo_search
├── utils/               # Validierung & History-Helfer
└── ui/gradio_app.py     # Gradio Blocks UI (Streaming, Retry, Undo)
```

## Fehlerbehandlung

- Leere oder zu lange Eingaben werden vor dem API-Aufruf abgefangen
- DuckDuckGo-Fehler (Rate Limiting, keine Treffer) brechen die Recherche nicht ab
- API-Verbindungsfehler und Rate Limits werden als verständliche Chat-Nachricht angezeigt
- Bei fehlenden Suchdaten antwortet der Agent mit internem Wissen und explizitem Disclaimer
