from typing import Any

from pydantic_ai.messages import ModelMessage


def extract_text_content(content: Any) -> str:
    """Normalisiert Gradio-Content zu einem Text-String.

    Unterstützt:
    - einfache Strings
    - Gradio-6-Content-Blocks: [{"type": "text", "text": "..."}]
    - Tupel (Legacy-Format)
    """
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, tuple):
        parts = [str(item) for item in content if item is not None]
        return " ".join(parts)
    if isinstance(content, list):
        texts: list[str] = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text" and "text" in block:
                    texts.append(str(block["text"]))
                elif "text" in block:
                    texts.append(str(block["text"]))
            elif isinstance(block, str):
                texts.append(block)
        return " ".join(texts)
    return str(content)


def truncate_past_messages(
    messages: list[ModelMessage], index: int
) -> list[ModelMessage]:
    """Schneidet die Pydantic-AI-Message-History für Retry/Undo auf den gegebenen Index."""
    if index <= 0:
        return []
    return messages[:index]


def get_user_prompt_from_chatbot(chatbot: list[dict[str, Any]], index: int) -> str:
    """Extrahiert den User-Prompt aus einer Chatbot-Nachricht (messages-Format)."""
    message = chatbot[index]
    return extract_text_content(message.get("content", ""))
