import math
import httpx

OLLAMA = "http://localhost:11434/api/generate"
MODEL = "gemma4:e2b"
BOS = "<bos>"                  # Gemma's start token, from video 1.4

PROMPTS = [
    "He hit the ball with his bat and scored a",
    "A bat flew out of the cave and into the",
    "The trophy did not fit in the suitcase because the trophy was too",
    "Ravi was born in Japan. He moved to India at 20, studied in Pune, "
    "and now works in Mumbai. His first language is",
]


def top_next_tokens(text, k=3):
    response = httpx.post(OLLAMA, timeout=120, json={
        "model": MODEL,
        "prompt": BOS + text,
        "raw": True,
        "stream": False,
        "logprobs": True,
        "top_logprobs": k,
        "options": {"num_predict": 1, "temperature": 0},
    })
    first = response.json()["logprobs"][0]
    return [(t["token"], math.exp(t["logprob"])) for t in first["top_logprobs"]]


for text in PROMPTS:
    print(text)
    for token, p in top_next_tokens(text):
        print(f"   {token!r:12} {p:6.1%}")
    print()