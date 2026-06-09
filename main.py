import sys

from dotenv import load_dotenv

load_dotenv()

from agent.chat_agent import get_chat_agent
from ui.gradio_app import demo

if __name__ == "__main__":
    try:
        get_chat_agent()
    except ValueError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    demo.launch()
