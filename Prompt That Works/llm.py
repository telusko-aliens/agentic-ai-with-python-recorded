# llm.py: the one place that talks to a model
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                  # reads OPENAI_API_KEY from .env
client = OpenAI()              # finds OPENAI_API_KEY by itself
MODEL = "gpt-6-luna"


def ask(messages, effort="none", model=MODEL):
    """Send the messages, return the model's reply. effort="none" means no thinking: fast and cheap."""
    reply = client.chat.completions.create(model=model, messages=messages, reasoning_effort=effort)
    return reply.choices[0].message.content