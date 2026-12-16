from collections import Counter
import httpx

URL = "http://localhost:11434/api/generate"
PROMPT = "Once upon a time, there was a"
# The three dials. top_k 0 and top_p 1 mean: no cut.
DIALS = {"temperature": 1, "top_k": 0, "top_p": 0.5}

picks = Counter()                                    # counts how often each token came back
for _ in range(100):
    response = httpx.post(URL, timeout=120, json={
        "model": "gemma4:e2b-it-q4_K_M",
        "prompt": PROMPT,
        "raw": True,                                 # our text as it is, no chat template
        "stream": False,
        "options": {**DIALS, "num_predict": 1},      # the dials, and just ONE token
    })
    picks[response.json()["response"]] += 1

print("different tokens:", len(picks), "of 100 picks")
for token, count in picks.most_common(8):            # the 8 most picked
    print(f"{token!r:12} {count:3}  {'#' * count}")