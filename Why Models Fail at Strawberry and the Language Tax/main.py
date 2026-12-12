import tiktoken
from tokenizers import Tokenizer

gpt4 = tiktoken.get_encoding("cl100k_base")    # GPT-4 (2023)
gpt6 = tiktoken.get_encoding("o200k_base")     # GPT-4o up to GPT-6.2
gemma = Tokenizer.from_pretrained("google/gemma-4-E2B-it")

PAIRS = [
    ("What is the capital of India?",
     "भारत की राजधानी क्या है?"),
    ("I am learning artificial intelligence with Python.",
     "मैं पायथन के साथ आर्टिफिशियल इंटेलिजेंस सीख रहा हूँ।"),
]


def counts(text):
    return {
        "GPT-4": len(gpt4.encode(text)),
        "GPT-6.2": len(gpt6.encode(text)),
        "Gemma 4": len(gemma.encode(text, add_special_tokens=False).ids),
    }


for english, hindi in PAIRS:
    en, hi = counts(english), counts(hindi)
    print(english)
    print(hindi)
    print(f"   {'':9}{'English':>8}{'Hindi':>7}")
    for name in en:
        print(f"   {name:9}{en[name]:8}{hi[name]:7}   Hindi vs English: {hi[name] / en[name]:.1f}x")
    print()