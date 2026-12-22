# orders_typed.py: Riya gives the model a form to fill in
from pydantic import BaseModel

from llm import ask_typed


class Item(BaseModel):
    dish: str
    quantity: int | None      # None: the customer did not say


class Order(BaseModel):
    items: list[Item]
    area: str | None
    time: str | None


# The same six chat messages from the "order" pile at Tiffin Rocket (made up)
MESSAGES = [
    "2 Masala Dosa and 1 Filter Coffee to Aundh by 8 pm pls",
    "2 idli plate, 1 filter coffee. Aundh. pls fast anna",
    "half dozen vada pav and 2 nimbu pani to Baner at 5",
    "3 veg pulao",
    "need dosa for the whole team today evening, Hinjewadi",
    "2 idli and a coffee, Baner, 9 am tomorrow",
]

PROMPT = "Turn the customer's message into an order for the kitchen."

for message in MESSAGES:
    order = ask_typed([{"role": "developer", "content": PROMPT},
                       {"role": "user", "content": message}], Order)
    plates = [item.quantity for item in order.items]
    if None in plates or order.area is None:
        print("ask the customer |", message)
    else:
        print(sum(plates), "plates |", order.area, "|", order.time)