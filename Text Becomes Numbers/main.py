import tiktoken

enc = tiktoken.get_encoding("o200k_base")   # OpenAI's tokenizer: GPT-4o up to GPT-6.2


def show(text):
    ids = enc.encode(text)
    pieces = [enc.decode([i]) for i in ids]
    print(repr(text))
    print("   count: ", len(ids))
    print("   pieces:", " | ".join(repr(p) for p in pieces))
    print("   ids:   ", ids)
    print()


for text in [
    "The capital of France is Paris",
    "Paris",
    "paris",
    "Telusko",
    "Navin Reddy",
]:
    show(text)