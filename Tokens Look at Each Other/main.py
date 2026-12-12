import math

# Two made-up numbers per token: (sport, animal)
tokens = {
    "the":  [0, 0],
    "ball": [3, 0],
    "bat":  [1, 1],
}

me = "bat"      # the token that is looking

# 1. Score every token against "bat": multiply and add
scores = {}
for word, vector in tokens.items():
    scores[word] = sum(a * b for a, b in zip(tokens[me], vector))

# 2. Turn the scores into weights that add up to 100%
total = sum(math.exp(s) for s in scores.values())
weights = {word: math.exp(s) / total for word, s in scores.items()}

# 3. Blend: the new "bat" is a weighted mix of all the tokens
new_bat = [0, 0]
for word, vector in tokens.items():
    for i in range(2):
        new_bat[i] += weights[word] * vector[i]

for word in tokens:
    print(f"{word:5} score {scores[word]}   weight {weights[word]:6.1%}")
print()
print("bat before:", tokens[me])
print("bat after: ", [round(x, 2) for x in new_bat])