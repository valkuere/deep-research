# Pydantic AI & Gradio Chatbot

Textbasierter Chatbot mit **Pydantic AI** (Agent + Tool-Calling) und **Gradio** als Weboberfläche. Nutzt die OpenAI API (Standard: `gpt-4o`).

## Voraussetzungen

- Python **3.12.10**
- OpenAI API-Key

## Installation

```bash
cd 02-chatbot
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
OPENAI_MODEL=gpt-4o
```

Das Modell lässt sich jederzeit über `OPENAI_MODEL` wechseln (z. B. `gpt-4o-mini`).

## Starten

```bash
python main.py
```

Die Gradio-Oberfläche öffnet sich im Browser (Standard: `http://127.0.0.1:7860`).

## Funktionen

- **Multi-Turn-Chat:** Konversationsverlauf über `gr.State` mit nativen Pydantic-AI-Messages
- **Streaming:** Antworten werden live gestreamt
- **Tools:**
  - `get_current_time` — aktuelle Systemzeit
  - `query_database` — simulierte Produktdatenbank (Produkte A/B/C, Versand, Rückgabe)
- **Tool-Visualisierung:** Tool-Aufrufe und -Ergebnisse sind im Chat sichtbar
- **Retry / Undo:** Letzte Nachricht wiederholen oder rückgängig machen

## Beispiel-Prompts

- „Wie spät ist es gerade?"
- „Was kostet Produkt A?"
- „Wie lange dauert der Versand?"
- „Erkläre mir den Unterschied zwischen Produkt A und Produkt B."

## Projektstruktur

```
02-chatbot/
├── main.py              # Einstiegspunkt
├── config.py            # Umgebungsvariablen
├── agent/chat_agent.py  # Pydantic-AI-Agent
├── tools/local_tools.py # Lokale Werkzeuge
├── utils/               # Validierung & History-Helfer
└── ui/gradio_app.py     # Gradio Blocks UI
```

## Fehlerbehandlung

- Leere oder zu lange Eingaben werden vor dem API-Aufruf abgefangen
- API-Verbindungsfehler und Rate Limits werden als verständliche Chat-Nachricht angezeigt
- Tool-Fehler werden abgefangen und dem Modell als lesbare Meldung zurückgegeben
