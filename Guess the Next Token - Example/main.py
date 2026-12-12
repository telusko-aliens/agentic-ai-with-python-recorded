import math
import httpx

OLLAMA = "http://localhost:11434/api/generate"   # Ollama's own API, not the OpenAI one
MODEL = "llama3.2:3b"           # from now on: Llama 3.2, 3B effective


def top_next_tokens(text, k=5):
    response = httpx.post(OLLAMA, timeout=120, json={
        "model": MODEL,
        "prompt": text,
        "raw": True,              # send our text exactly as it is
        "stream": False,
        "logprobs": True,         # give us the probabilities
        "top_logprobs": k,        # for the k most likely tokens
        "options": {"num_predict": 1, "temperature": 0},   # just ONE token
    })
    first = response.json()["logprobs"][0]
    return [(t["token"], math.exp(t["logprob"])) for t in first["top_logprobs"]]


PROMPTS = [
    "The capital of France is",
    "Once upon a time, there was a",
    "My favourite programming language is",
]

for text in PROMPTS:
    print(text)
    for token, p in top_next_tokens(text):
        print(f"  {token!r:14} {p:6.1%}  {'#' * round(p * 40)}")
    print()