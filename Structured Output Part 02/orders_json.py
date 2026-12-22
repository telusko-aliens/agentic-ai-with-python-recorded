# orders_json.py: Riya asks for JSON in words
import json

from llm import ask

# Six chat messages from the "order" pile at Tiffin Rocket (made up)
MESSAGES = [
    "2 Masala Dosa and 1 Filter Coffee to Aundh by 8 pm pls",
    "2 idli plate, 1 filter coffee. Aundh. pls fast anna",
    "half dozen vada pav and 2 nimbu pani to Baner at 5",
    "3 veg pulao",
    "need dosa for the whole team today evening, Hinjewadi",
    "2 idli and a coffee, Baner, 9 am tomorrow",
]

PROMPT = ("Turn the customer's message into an order for the kitchen. Reply only in JSON "
          "with these keys: items (a list, each with dish and quantity), area, time.")

for message in MESSAGES:
    reply = ask([{"role": "developer", "content": PROMPT},
                 {"role": "user", "content": message}])
    order = json.loads(reply)
    plates = sum(item["quantity"] for item in order["items"])
    print(plates, "plates |", order["area"], "|", order["time"])