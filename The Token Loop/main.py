import httpx

OLLAMA = "http://localhost:11434/api/generate"
MODEL = "gemma4:e2b"
BOS = "<bos>"

text = "when there is a will"

for step in range(1, 20):
    response = httpx.post(OLLAMA, timeout=120, json={
        "model": MODEL,
        "prompt": BOS + text,
        "raw": True,
        "stream": False,
        "options": {"num_predict": 1, "temperature": 0},   # one token per call
    })
    token = response.json()["response"]
    if token == "":
        print(f"step {step}: the model chose to stop")
        break
    text += token                     # append it, and go again
    print(f"step {step}: added {token!r:12} -> {text}")