from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from config import get_settings

_chat_agent: Agent | None = None


def get_chat_agent() -> Agent:
    global _chat_agent
    if _chat_agent is not None:
        return _chat_agent

    settings = get_settings()
    settings.validate_api_key()

    model = OpenAIChatModel(
        settings.openai_model,
        provider=OpenAIProvider(api_key=settings.openai_api_key),
    )
    _chat_agent = Agent(
        model=model,
        instructions=(
            "Du bist ein hilfreicher Assistent. "
            "Antworte auf Deutsch, es sei denn, der Nutzer schreibt in einer anderen Sprache. "
            "Nutze die verfügbaren Werkzeuge, wenn sie zur Beantwortung der Frage notwendig sind. "
            "Sei präzise und freundlich."
        ),
        retries=2,
    )

    from tools.local_tools import register_tools

    register_tools(_chat_agent)
    return _chat_agent
