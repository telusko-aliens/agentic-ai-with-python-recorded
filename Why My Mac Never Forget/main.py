import httpx

URL = "http://localhost:11434/api/chat"   # Ollama's own chat API

# First, we tell the model our name
chat = [
    {"role": "user", "content": "Hi! My name is Navin and I teach Java."},
    {"role": "assistant", "content": "Nice to meet you, Navin!"},
]

# Then a long chat: more questions and answers
for n in range(1, 201):
    chat.append({"role": "user", "content": f"What is {n} times 7?"})
    chat.append({"role": "assistant", "content": f"{n} times 7 is {n * 7}."})

# Last question: does it still know us?
chat.append({"role": "user", "content": "What is my name?"})

response = httpx.post(URL, timeout=300, json={
    "model": "gemma4:e2b-it-q4_K_M",
    "messages": chat,
    "stream": False,
    "think": False,                                   # just answer, no thinking first
    "options": {"num_ctx": 4096, "temperature": 0},   # the context window: 4,096 tokens
})
data = response.json()
print("Messages sent:", len(chat))
print("Tokens read:  ", f"{data['prompt_eval_count']:,}")
print("Answer:       ", data["message"]["content"])
print("Stopped:      ", data["done_reason"])