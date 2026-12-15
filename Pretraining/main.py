import httpx

URL = "http://localhost:11434/api/generate"   # one prompt in, text out
PROMPT = "What is the capital of France?"

for model in ["llama3.2:3b-text-q4_K_M", "llama3.2:3b"]:   # before tuning, after tuning
    response = httpx.post(URL, timeout=120, json={
        "model": model,
        "prompt": PROMPT,
        "stream": False,
        "options": {"temperature": 0, "num_predict": 60},   # same output every run, at most 60 tokens
    })
    print("==", model)
    print(response.json()["response"])
    print()