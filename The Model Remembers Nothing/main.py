from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")


def ask(messages):
    response = client.chat.completions.create(
        model="gemma4:e2b",
        messages=messages,
        temperature=0,
    )
    answer = response.choices[0].message.content
    print(f"  sent {response.usage.prompt_tokens} tokens -> {answer}\n")
    return answer


print("Call 1: introduce myself")
messages = [{"role": "user", "content": "Hi! My name is Navin and I teach Java."}]
reply = ask(messages)

print("Call 2: a new call, no history")
ask([{"role": "user", "content": "What is my name?"}])

print("Call 3: send the history again")
messages.append({"role": "assistant", "content": reply})
messages.append({"role": "user", "content": "What is my name?"})
ask(messages)