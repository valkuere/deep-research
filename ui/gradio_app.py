from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import gradio as gr
from openai import APIConnectionError, RateLimitError
from pydantic import BaseModel
from pydantic_ai import ToolCallPart, ToolReturnPart
from pydantic_ai.exceptions import ModelHTTPError

from agent.chat_agent import get_chat_agent
from utils.history import get_user_prompt_from_chatbot, truncate_past_messages
from utils.validation import validate_user_input

TOOL_DISPLAY_NAMES: dict[str, str] = {
    "get_current_date": "Aktuelles Datum",
    "duckduckgo_search": "Web-Suche",
}


def _format_api_error(exc: Exception) -> str:
    if isinstance(exc, RateLimitError):
        return (
            "Die OpenAI-API hat das Anfrage-Limit erreicht (Rate Limit). "
            "Bitte warte einen Moment und versuche es erneut."
        )
    if isinstance(exc, APIConnectionError):
        return (
            "Verbindung zur OpenAI-API fehlgeschlagen. "
            "Bitte prüfe deine Internetverbindung und den API-Key."
        )
    if isinstance(exc, ModelHTTPError):
        return f"API-Fehler (Status {exc.status_code}): {exc.body}"
    return f"Unerwarteter Fehler: {exc}"


async def stream_from_agent(
    prompt: str,
    chatbot: list[dict[str, Any]],
    past_messages: list[Any],
) -> AsyncIterator[tuple[gr.Textbox, list[dict[str, Any]], list[Any]]]:
    validation_error = validate_user_input(prompt)
    if validation_error:
        chatbot = list(chatbot)
        chatbot.append({"role": "user", "content": prompt})
        chatbot.append({"role": "assistant", "content": validation_error})
        yield gr.Textbox(interactive=True, value=""), chatbot, past_messages
        return

    chatbot = list(chatbot)
    chatbot.append({"role": "user", "content": prompt})
    yield gr.Textbox(interactive=False, value=""), chatbot, gr.skip()

    try:
        agent = get_chat_agent()
        async with agent.run_stream(prompt, message_history=past_messages) as result:
            for message in result.new_messages():
                for part in message.parts:
                    if isinstance(part, ToolCallPart):
                        call_args = part.args_as_json_str()
                        metadata: dict[str, str] = {
                            "title": (
                                f"🛠️ {TOOL_DISPLAY_NAMES.get(part.tool_name, part.tool_name)}"
                            ),
                        }
                        if part.tool_call_id is not None:
                            metadata["id"] = part.tool_call_id

                        chatbot.append(
                            {
                                "role": "assistant",
                                "content": f"Parameter: {call_args}",
                                "metadata": metadata,
                            }
                        )
                    elif isinstance(part, ToolReturnPart):
                        for gr_message in chatbot:
                            if (
                                gr_message.get("metadata", {}).get("id", "")
                                == part.tool_call_id
                            ):
                                if isinstance(part.content, BaseModel):
                                    output = part.content.model_dump_json()
                                else:
                                    output = json.dumps(
                                        part.content, ensure_ascii=False
                                    )
                                gr_message["content"] += f"\nAusgabe: {output}"
                    yield gr.skip(), chatbot, gr.skip()

            chatbot.append({"role": "assistant", "content": ""})
            async for text in result.stream_text():
                chatbot[-1]["content"] = text
                yield gr.skip(), chatbot, gr.skip()

            past_messages = result.all_messages()
            yield gr.Textbox(interactive=True), gr.skip(), past_messages

    except (RateLimitError, APIConnectionError, ModelHTTPError, Exception) as exc:
        error_message = _format_api_error(exc)
        if chatbot and chatbot[-1].get("role") == "assistant" and not chatbot[-1].get(
            "content"
        ):
            chatbot[-1]["content"] = error_message
        else:
            chatbot.append({"role": "assistant", "content": error_message})
        yield gr.Textbox(interactive=True), chatbot, past_messages


async def handle_retry(
    chatbot: list[dict[str, Any]],
    past_messages: list[Any],
    retry_data: gr.RetryData,
) -> AsyncIterator[tuple[gr.Textbox, list[dict[str, Any]], list[Any]]]:
    new_history = chatbot[: retry_data.index]
    previous_prompt = get_user_prompt_from_chatbot(chatbot, retry_data.index)
    truncated_messages = truncate_past_messages(past_messages, retry_data.index)
    async for update in stream_from_agent(
        previous_prompt, new_history, truncated_messages
    ):
        yield update


def undo(
    chatbot: list[dict[str, Any]],
    past_messages: list[Any],
    undo_data: gr.UndoData,
) -> tuple[str, list[dict[str, Any]], list[Any]]:
    new_history = chatbot[: undo_data.index]
    truncated_messages = truncate_past_messages(past_messages, undo_data.index)
    prompt = get_user_prompt_from_chatbot(chatbot, undo_data.index)
    return prompt, new_history, truncated_messages


def select_data(message: gr.SelectData) -> str:
    return message.value["text"]


with gr.Blocks(title="Pydantic AI Deep Research Agent") as demo:
    gr.HTML(
        """
<div style="display: flex; justify-content: center; align-items: center; gap: 2rem; padding: 1rem; width: 100%">
    <div>
        <h1 style="margin: 0 0 0.5rem 0">Pydantic AI Deep Research Agent</h1>
        <p style="margin: 0; color: #666;">
            Recherchiert komplexe Themen eigenständig mit DuckDuckGo und erstellt strukturierte Markdown-Berichte.
        </p>
    </div>
</div>
"""
    )
    past_messages = gr.State([])
    chatbot = gr.Chatbot(
        label="Chat",
        height=500,
        examples=[
            {"text": "Analysiere die Nvidia-Aktie (NVDA) – Kennzahlen, News und Risiken."},
            {"text": "Was sind die größten Risiken und Chancen von Bitcoin im Jahr 2026?"},
            {"text": "Gib mir einen Überblick über die aktuellen KI-Modelle von OpenAI, Google und Anthropic."},
        ],
    )
    with gr.Row():
        prompt = gr.Textbox(
            lines=1,
            show_label=False,
            placeholder="Stelle eine Frage …",
            scale=9,
        )
        submit_btn = gr.Button("Senden", scale=1, variant="primary")

    prompt.submit(
        stream_from_agent,
        inputs=[prompt, chatbot, past_messages],
        outputs=[prompt, chatbot, past_messages],
    )
    submit_btn.click(
        stream_from_agent,
        inputs=[prompt, chatbot, past_messages],
        outputs=[prompt, chatbot, past_messages],
    )
    chatbot.example_select(select_data, None, [prompt])
    chatbot.retry(
        handle_retry, [chatbot, past_messages], [prompt, chatbot, past_messages]
    )
    chatbot.undo(undo, [chatbot, past_messages], [prompt, chatbot, past_messages])
