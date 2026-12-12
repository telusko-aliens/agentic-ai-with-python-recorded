from tokenizers import Tokenizer

# Downloads Gemma 4's tokenizer.json once (about 32 MB), then works offline
tok = Tokenizer.from_pretrained("google/gemma-4-E2B-it")
print(f"Gemma 4 vocabulary: {tok.get_vocab_size():,} tokens\n")


def show(text):
    enc = tok.encode(text, add_special_tokens=False)    # just our text, no <bos>
    pieces = [t.replace("▁", " ") for t in enc.tokens]  # Gemma writes a space as ▁
    print(repr(text))
    print("   count: ", len(enc.ids))
    print("   pieces:", " | ".join(repr(p) for p in pieces))
    print("   ids:   ", enc.ids)
    print()


for text in [
    "The capital of France is Paris",
    "Paris",
    "paris",
    "Telusko",
    "Navin Reddy",
]:
    show(text)