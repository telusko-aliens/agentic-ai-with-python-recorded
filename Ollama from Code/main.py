import time
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # the client needs a value, Ollama ignores it
)

start = time.perf_counter()
response = client.chat.completions.create(
    model="gemma4:12b",
    messages=[
        {"role": "user", "content": "Explain what an API is in one sentence."}
    ],
)
seconds = time.perf_counter() - start

print("model :", response.model)
print("answer:", response.choices[0].message.content)
print("tokens:", response.usage.prompt_tokens, "in,", response.usage.completion_tokens, "out")
print("time  :", round(seconds, 1), "seconds")
