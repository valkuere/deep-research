MAX_INPUT_LENGTH = 4000


def validate_user_input(message: str) -> str | None:
    """Validiert die Benutzereingabe. Gibt eine Fehlermeldung zurück oder None bei gültiger Eingabe."""
    stripped = message.strip()
    if not stripped:
        return "Bitte gib eine Nachricht ein."
    if len(stripped) > MAX_INPUT_LENGTH:
        return f"Die Nachricht ist zu lang (max. {MAX_INPUT_LENGTH} Zeichen)."
    return None
