import httpx

URL = "http://localhost:11434/api/chat"
MENU = open("menu.txt").read()
RULE = "Reply with only the final answer, in one short line."
QUESTION = "Is the monthly lunch plan cheaper than buying 22 Mini Thalis one at a time? How many rupees do I save with the plan?"

data = httpx.post(URL, timeout=300, json={
    "model": "gemma4:e2b-it-q4_K_M",
    "messages": [{"role": "system", "content": MENU + "\n\n" + RULE}, {"role": "user", "content": QUESTION}],
    "stream": False,
    "think": False,                              # just answer
    "options": {"temperature": 0},
}).json()
message = data["message"]
print("Q:", QUESTION)
print("THINKING:", message.get("thinking") or "(none)")
print("A:", message["content"].strip())
print(f"   wrote {data['eval_count']:,} tokens in {data['eval_duration'] / 1e9:.2f} s")