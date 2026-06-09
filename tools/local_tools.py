from datetime import datetime

from pydantic_ai import Agent

SIMULATED_DATABASE: dict[str, str] = {
    "produkt_a": "Produkt A kostet 29,99 €. Ein vielseitiges Einstiegsprodukt.",
    "produkt_b": "Produkt B kostet 49,99 €. Premium-Variante mit erweiterten Funktionen.",
    "produkt_c": "Produkt C kostet 99,99 €. Enterprise-Lösung für professionelle Anwender.",
    "faq_versand": "Der Versand dauert in der Regel 2–5 Werktage innerhalb Deutschlands.",
    "faq_rueckgabe": "Rückgaben sind innerhalb von 30 Tagen nach Erhalt möglich.",
}


def register_tools(agent: Agent) -> None:
    @agent.tool_plain
    def get_current_time() -> str:
        """Gibt die aktuelle Systemzeit zurück.

        Nutze dieses Werkzeug, wenn der Nutzer nach der aktuellen Uhrzeit oder dem Datum fragt.
        """
        try:
            return datetime.now().isoformat(timespec="seconds")
        except Exception as exc:
            return f"Fehler beim Abrufen der Systemzeit: {exc}"

    @agent.tool_plain
    def query_database(query: str) -> str:
        """Durchsucht eine simulierte Produktdatenbank nach Informationen.

        Args:
            query: Suchbegriff oder Produktname (z. B. 'produkt_a', 'versand', 'rückgabe').

        Nutze dieses Werkzeug, wenn der Nutzer nach Produkten, Preisen oder FAQ-Informationen fragt.
        """
        try:
            normalized = query.strip().lower().replace(" ", "_")
            if normalized in SIMULATED_DATABASE:
                return SIMULATED_DATABASE[normalized]

            for key, value in SIMULATED_DATABASE.items():
                if normalized in key or key in normalized:
                    return value

            available = ", ".join(SIMULATED_DATABASE.keys())
            return (
                f"Kein Eintrag für '{query}' gefunden. "
                f"Verfügbare Schlüssel: {available}"
            )
        except Exception as exc:
            return f"Fehler bei der Datenbankabfrage: {exc}"
