import httpx

URL = "http://localhost:11434/api/chat"
PROMPT = "Write the first sentence of a story about a robot who learns to cook."
# The three dials. top_k 0 and top_p 1 mean: no cut.
DIALS = {"temperature": 2, "top_k": 0, "top_p": 1}

for i in range(1, 6):
    response = httpx.post(URL, timeout=120, json={
        "model": "gemma4:e2b-it-q4_K_M",
        "messages": [{"role": "user", "content": PROMPT}],
        "stream": False,
        "think": False,                              # just answer
        "options": {**DIALS, "num_predict": 48},     # the dials, and at most 48 tokens
    })
    print(f"{i}. {response.json()['message']['content']}\n")