from __future__ import annotations

import asyncio
from datetime import datetime

from ddgs import DDGS
from pydantic_ai import Agent

MAX_BODY_LENGTH = 500
MAX_RESULTS = 5


def _run_ddg_search(keyword: str) -> list[dict[str, str]]:
    results = list(DDGS().text(keyword, max_results=MAX_RESULTS))
    trimmed: list[dict[str, str]] = []
    for r in results:
        trimmed.append(
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": (r.get("body") or "")[:MAX_BODY_LENGTH],
            }
        )
    return trimmed


def register_tools(agent: Agent) -> None:
    @agent.tool_plain
    def get_current_date() -> str:
        """Gibt das aktuelle Datum und die Uhrzeit zurück.

        Rufe dieses Werkzeug als erstes auf, um den zeitlichen Bezugspunkt der Recherche festzulegen.
        """
        try:
            return datetime.now().isoformat(timespec="seconds")
        except Exception as exc:
            return f"Fehler beim Abrufen des Datums: {exc}"

    @agent.tool_plain
    async def duckduckgo_search(keyword: str) -> str:
        """Führt eine Websuche mit DuckDuckGo durch und gibt die Top-5-Ergebnisse zurück.

        Args:
            keyword: Der Suchbegriff oder die Suchphrase (z. B. "Nvidia Q1 2026 Ergebnisse").

        Gibt eine formatierte Liste mit Titel, URL und Snippet pro Ergebnis zurück.
        Nutze dieses Werkzeug für jedes geplante Such-Keyword einzeln.
        """
        try:
            results = await asyncio.to_thread(_run_ddg_search, keyword)
            if not results:
                return (
                    f"Keine Suchergebnisse für '{keyword}' gefunden. "
                    "Fahre mit den nächsten Keywords fort und nutze dein internes Wissen mit Disclaimer."
                )
            lines: list[str] = [f"Suchergebnisse für: {keyword}\n"]
            for i, r in enumerate(results, start=1):
                lines.append(f"{i}. **{r['title']}**")
                lines.append(f"   URL: {r['url']}")
                lines.append(f"   {r['snippet']}")
                lines.append("")
            return "\n".join(lines)
        except Exception as exc:
            return (
                f"Fehler bei der DuckDuckGo-Suche für '{keyword}': {exc}. "
                "Fahre mit den verbleibenden Keywords fort."
            )
