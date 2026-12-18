import os
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                                        # reads OPENROUTER_API_KEY from .env
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))

MENU = f"Menu loaded at {time.strftime('%H:%M:%S')}\n" + open("menu.txt").read()
QUESTIONS = ["How much is the Punjabi Thali?", "How much is the Masala Dosa?", "How much is the Gulab Jamun?"]

for question in QUESTIONS:
    response = client.chat.completions.create(
        model="openai/gpt-6.2-sol",
        messages=[{"role": "system", "content": MENU}, {"role": "user", "content": question}],
        max_tokens=40,
        extra_body={"provider": {"only": ["openai"]}},   # keep every call with one company
    )
    usage = response.usage                           # the bill for this call
    cached = usage.prompt_tokens_details.cached_tokens or 0
    print("Q:", question)
    print("A:", (response.choices[0].message.content or "").strip().split("\n")[0][:70])
    print(f"   read  {usage.prompt_tokens:,} tokens ({cached:,} from cache) | bill ${usage.cost:.6f}")
