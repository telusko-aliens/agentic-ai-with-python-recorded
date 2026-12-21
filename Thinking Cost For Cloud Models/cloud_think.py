import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                                        # reads OPENROUTER_API_KEY from .env
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))

MENU = open("menu.txt").read()
RULE = "Reply with only the final answer, in one short line."
QUESTION = "Is the monthly lunch plan cheaper than buying 22 Mini Thalis one at a time? How many rupees do I save with the plan?"

response = client.chat.completions.create(
    model="openai/gpt-6.2-sol",
    messages=[{"role": "system", "content": MENU + "\n\n" + RULE}, {"role": "user", "content": QUESTION}],
    max_tokens=2000,
    extra_body={"provider": {"only": ["openai"]}, "reasoning": {"effort": "xhigh"}},   # keep every call with one company
)
usage = response.usage                               # the bill for this call
thinking = usage.completion_tokens_details.reasoning_tokens or 0
print("Q:", QUESTION)
print("A:", (response.choices[0].message.content or "(empty)").strip())
print(f"   wrote {usage.completion_tokens:,} tokens ({thinking:,} of them thinking) | bill ${usage.cost:.6f}")