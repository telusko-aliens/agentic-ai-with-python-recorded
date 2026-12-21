import math
import os
import re
import time

import httpx
import tiktoken
from dotenv import load_dotenv
from openai import OpenAI


MODEL = "openai/gpt-6-luna"      # a cloud model: Luna   # a cloud model: Terra                  # "gemma" runs on this laptop, for free. Or a cloud model from PRICES
TEMPERATURE = 0                  # Gemma only. 0 = the most likely token, every time
WINDOW = 4096                    # Gemma only. The most tokens it may read
CALLS_PER_DAY = 3000

# US dollars per 1 million tokens. OpenRouter's price list on 19 Dec 2026. Prices change: check the date.
PRICES = {
    "openai/gpt-6.2-sol":   {"input": 2.00, "saved": 2.50,  "cached": 0.10, "output": 10.00},
    "openai/gpt-6.1-terra": {"input": 1.00, "saved": 1.25,  "cached": 0.05, "output": 5.00},
    "openai/gpt-6-luna":    {"input": 0.10, "saved": 0.125, "cached": 0.01, "output": 0.50},
}

CLOUD_WINDOW = 1_050_000

MENU = open("menu.txt", encoding="utf-8").read()
RULE = "Answer from the menu only, in one short line."
# One test chat, and the right number for each answer (None: there is no number to get right)
CHAT = [
    ("How much is the Punjabi Thali?", 180),
    ("Is it spicy?", None),
    ("पंजाबी थाळीची किंमत किती आहे?", 180),      # the first question again, in Marathi
    ("How much is the Paneer Pizza?", None),           # not on the menu
    ("I want 2 Mini Thalis and 1 Masala Chai, delivered to Baner. What do I pay in total?", 270),
]

counter = tiktoken.get_encoding("o200k_base")       # OpenAI's tokenizer
MENU_NUMBERS = {int(n) for n in re.findall(r"\d+", MENU)}

def ask_gemma(chat):
    data = httpx.post("http://localhost:11434/api/chat", timeout=300, json={
        "model": "gemma4:e2b-it-q4_K_M",
        "messages": chat,
        "stream": False,
        "think": False,                              # just answer
        "logprobs": True,                            # how likely each token was
        "top_logprobs": 3,                           # and the 3 most likely choices
        "options": {"temperature": TEMPERATURE, "num_ctx": WINDOW},
    }).json()
    if "error" in data:                              # for example: the menu does not fit in the window
        raise SystemExit("Ollama says: " + data["error"])
    first = data["logprobs"][0]["top_logprobs"]      # the choices for the first token of the answer
    return {"answer": data["message"]["content"], "read": data["prompt_eval_count"],
            "cached": data.get("prompt_eval_cached_count", 0), "saved": 0,
            "thinking": 0, "wrote": data["eval_count"], "window": WINDOW, "bill": 0.0,
            "first": "  ".join(f"{t['token']!r} {math.exp(t['logprob']):.0%}" for t in first)}



def ask_cloud(chat):
    response = client.chat.completions.create(
        model=MODEL,
        messages=chat,
        max_tokens=300,
        extra_body={"provider": {"only": ["openai"]}},   # keep every call with one company
    )
    usage = response.usage                           # the bill for this call
    return {"answer": response.choices[0].message.content or "", "read": usage.prompt_tokens,
            "cached": usage.prompt_tokens_details.cached_tokens or 0,
            "saved": getattr(usage.prompt_tokens_details, "cache_write_tokens", 0) or 0,
            "thinking": usage.completion_tokens_details.reasoning_tokens or 0,
            "wrote": usage.completion_tokens, "window": CLOUD_WINDOW, "bill": usage.cost, "first": None}


def bill(model, input=0, saved=0, cached=0, output=0):
    price = PRICES[model]
    return (input * price["input"] + saved * price["saved"] + cached * price["cached"] + output * price["output"]) / 1_000_000


def check(answer, right):
    numbers = [int(n) for n in re.findall(r"\d+", answer)]
    if right is None:                                # any number here must come from the menu
        made_up = [n for n in numbers if n not in MENU_NUMBERS]
        return f"MADE UP: {made_up}" if made_up else "ok"
    return "right" if right in numbers else f"WRONG, the menu says {right}"

if MODEL != "gemma":
    load_dotenv()                                    # reads OPENROUTER_API_KEY from .env
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))

chat = [{"role": "system", "content": MENU + "\n\n" + RULE}]
costs = []
for question, right in CHAT:
    chat.append({"role": "user", "content": question})
    start = time.time()
    r = ask_gemma(chat) if MODEL == "gemma" else ask_cloud(chat)
    seconds = time.time() - start
    chat.append({"role": "assistant", "content": r["answer"]})

    fresh = r["read"] - r["cached"] - r["saved"]
    cost = 0.0 if MODEL == "gemma" else bill(MODEL, fresh, r["saved"], r["cached"], r["wrote"])
    costs.append(cost)
    print(f"Q: {question}   ({len(counter.encode(question))} tokens)")
    print(f"A: {r['answer'].strip()}")
    if r["first"]:
        print(f"   first token: {r['first']}")
    print(f"   read {r['read']:,} ({r['cached']:,} from cache) | window {r['read'] / r['window']:.1%} full"
          f" | wrote {r['wrote']} ({r['thinking']} thinking) | {seconds:.1f} s")
    print(f"   check: {check(r['answer'], right)} | my formula ${cost:.6f} | the real bill ${r['bill']:.6f}")
    print()

# ---- 5. The number for the boss ----
month = sum(costs) / len(costs) * CALLS_PER_DAY * 30
print(f"{MODEL}: ${sum(costs) / len(costs):.6f} a question, about ${month:,.2f} a month at {CALLS_PER_DAY:,} questions a day")
