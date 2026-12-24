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


def ask_typed(messages, form, effort="none", model=MODEL):
    """Send the messages and a form (a Pydantic class). Return the form, filled in by the model."""
    reply = client.chat.completions.parse(model=model, messages=messages,
                                          response_format=form, reasoning_effort=effort)
    answer = reply.choices[0].message
    if answer.refusal:             # the model said no, so there is no form to return
        raise RuntimeError("The model refused: " + answer.refusal)
    return answer.parsed