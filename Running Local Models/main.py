import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {"role": "user", "content": "Explain what an API is in one sentence."}
    ],
)

print("model :", response.model)
print("answer:", response.choices[0].message.content)
print("stop  :", response.choices[0].finish_reason)
print("tokens:", response.usage.prompt_tokens, "in,", response.usage.completion_tokens, "out")
