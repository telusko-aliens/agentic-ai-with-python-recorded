import math
import httpx

URL = "http://localhost:11434/api/chat"
# QUESTION = "Who won IPL 2025? Answer with just the team name."
QUESTION = "In which year did Navin Reddy start the Telusko YouTube channel? Answer with just the year."

chat = [
    {"role": "system", "content": "If you are not sure of the answer, say: I don't know."},
    {"role": "user", "content": QUESTION},
]

for i in range(1, 6):
    response = httpx.post(URL, timeout=120, json={
        "model": "gemma4:e2b-it-q4_K_M",
        "messages": chat,
        "stream": False,
        "think": False,          # just answer
        "logprobs": True,        # also send how likely each token was
    })
    data = response.json()
    weakest = min(math.exp(t["logprob"]) for t in data["logprobs"])   # its least sure token
    answer = data["message"]["content"] if weakest >= 0.5 else "I don't know."
    print(f"{i}. {answer:<24} least sure token: {weakest:.0%}")