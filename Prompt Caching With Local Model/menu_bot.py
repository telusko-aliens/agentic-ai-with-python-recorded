import time

import httpx

URL = "http://localhost:11434/api/chat"
MENU = f"Menu loaded at {time.strftime('%H:%M:%S')}\n" + open("menu.txt").read()
QUESTIONS = ["How much is the Punjabi Thali?", "How much is the Masala Dosa?", "How much is the Gulab Jamun?"]

for question in QUESTIONS:
    prompt = question + "\n\nAnswer in at most 50 words.\n\n" + MENU
    data = httpx.post(URL, timeout=300, json={
        "model": "gemma4:e2b-it-q4_K_M",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "think": False,                              # just answer
        "options": {"temperature": 0},
    }).json()
    cached = data.get("prompt_eval_cached_count", 0)
    print("Q:", question)
    print("A:", data["message"]["content"].strip().split("\n")[0][:70])
    print(f"   read  {data['prompt_eval_count']:,} tokens ({cached:,} from cache) in {data['prompt_eval_duration'] / 1e9:.2f} s")
    print(f"   wrote {data['eval_count']:,} tokens in {data['eval_duration'] / 1e9:.2f} s")
