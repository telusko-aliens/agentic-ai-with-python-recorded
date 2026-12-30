# llm.py: the one place that talks to a model
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                  # reads OPENAI_API_KEY from .env
client = OpenAI()              # finds OPENAI_API_KEY by itself
MODEL = "gpt-6-luna"
LOG = []                       # one entry for each call to the model: tokens and seconds


def ask(messages, effort="none", model=MODEL):
    """Send the messages, return the model's reply. effort="none" means no thinking: fast and cheap."""
    reply = client.chat.completions.create(model=model, messages=messages, reasoning_effort=effort)
    return reply.choices[0].message.content


def ask_typed(messages, form, effort="none", model=MODEL, check=None, tries=3):
    """Send the messages and a form (a Pydantic class). Return the form, filled in by the model.
    With a check (it returns what is wrong, or None): on a problem, send it back and ask again,
    at most `tries` calls in all. Returns None when the last try is still wrong."""
    messages = list(messages)      # our own copy: we add to it
    for attempt in range(tries):
        start = time.time()
        reply = client.chat.completions.parse(model=model, messages=messages,
                                              response_format=form, reasoning_effort=effort)
        used = reply.usage
        LOG.append({"tokens in": used.prompt_tokens, "from cache": used.prompt_tokens_details.cached_tokens,
                    "tokens out": used.completion_tokens, "seconds": round(time.time() - start, 1)})
        answer = reply.choices[0].message
        if answer.refusal:             # the model said no, so there is no form to return
            raise RuntimeError("The model refused: " + answer.refusal)
        problem = check(answer.parsed) if check else None
        if problem is None:
            return answer.parsed
        messages.append({"role": "assistant", "content": answer.content})
        messages.append({"role": "user", "content": problem})
    return None