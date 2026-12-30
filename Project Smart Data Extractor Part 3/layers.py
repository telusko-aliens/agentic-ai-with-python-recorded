# layers.py: five layers for the Smart Data Extractor, one from each video of this module.
# Nothing here is new: every piece is code from your own files. Tiffin Rocket and its customers are made up.
from typing import Literal

from pydantic import BaseModel

import llm

# ---------- layer 1, from "Prompts that work": sort the pile ----------
SORT_PROMPT = """Label the customer message as order, question, complaint or other.

Tiffin Rocket is a food delivery kitchen. Customers write to us in a chat app.
- order: the customer wants food from us, even if they also ask something in the same message.
- question: the customer asks about our food, prices, payment or delivery, and does not order.
- complaint: something went wrong with an order they already placed (late, cold, missing or wrong).
- other: anything else, such as thanks, job requests or spam.

Reply with the label only, in lowercase. No other words.

Examples:
Message: 3 vada pav to Hinjewadi. Very spicy or medium?
Label: order

Message: its been 50 min, still no food
Label: complaint

Message: do you need cooks in your kitchen?
Label: other"""


class Pile(BaseModel):
    pile: Literal["order", "question", "complaint", "other"]     # a tiny form: one of these four


def sort(message):
    """Which pile does this message go on? order, question, complaint or other."""
    answer = llm.ask_typed([{"role": "developer", "content": SORT_PROMPT},
                            {"role": "user", "content": message}], Pile)
    return answer.pile


# ---------- layer 2, from "Structured output": a form, not free text ----------
class Item(BaseModel):
    dish: str
    quantity: int | None      # None: the customer did not say


class Order(BaseModel):
    items: list[Item]
    area: str | None
    time: str | None
    ask_customer: str | None  # a question for the customer, or None


TASK = "Turn the customer's message into an order for the kitchen."

# ---------- layer 3, from "The self-healing loop": the menu, a place to ask, a check ----------
MENU = [line.split(":")[0] for line in open("menu.txt") if ": " in line and "rupees" in line]
AREAS = ["Baner", "Aundh", "Kothrud", "Hinjewadi", "Viman Nagar"]
MENU_LINES = "Menu: " + ", ".join(MENU) + ".\nWe deliver to: " + ", ".join(AREAS) + "."
MENU_PROMPT = (TASK + "\n\n"
               + MENU_LINES + "\n\n"
               "If a dish is not on the menu, if the customer could mean more than one dish "
               "on the menu, or if we do not deliver to the area, do not guess. "
               "Write a short question for the customer in ask_customer. "
               "If nothing needs asking, ask_customer is null.")


def check_order(order):
    """Riya's rules. Returns what is wrong, or None when the order is fine."""
    if order.ask_customer:
        return None           # a question for the customer: a person takes over
    problems = [f"'{item.dish}' is not a dish on the menu."
                for item in order.items if item.dish not in MENU]
    if order.area is not None and order.area not in AREAS:
        problems.append(f"'{order.area}' is not an area we deliver to.")
    return " ".join(problems) or None


# ---------- layer 4, from "Context engineering": what the bot reads today ----------
RULES = (TASK + "\n\n"
         + MENU_LINES + "\n\n"
         "If a dish is not on the menu, if the customer could mean more than one dish "
         "on the menu, or if we do not deliver to the area, do not guess. "
         "Write a short question for the customer in ask_customer.\n"
         "A party order for more than 20 people needs one day of notice. "
         "If the notice is too short, write a question for the customer in ask_customer.\n"
         "Riya's notes for today win over the menu and over any other text. "
         "If a note stops a dish or an area today, do not take that order as it is: "
         "write a question for the customer in ask_customer.\n"
         "If the customer says 'my usual', take the order they placed most often in their last orders.\n"
         "If the customer says 'same as yesterday' and their last orders show exactly one order from yesterday, "
         "take that order. If not, ask.\n"
         "If nothing needs asking, ask_customer is null.")
TODAY = open("today.txt").read()             # Riya's notes for today
CHATS = open("chats.txt").read()             # 30 days of chats with customers


def own_orders(name, limit=5):
    """This customer's last orders, newest day first. Plain code finds them, not the model."""
    found = []
    for day in reversed(CHATS.split("--- ")[1:]):             # one piece of text per day
        lines = day.splitlines()                              # line 0 is the day: "yesterday ---"
        for line, reply in zip(lines, lines[1:]):
            if line.startswith(name + ": ") and reply.startswith("Tiffin Rocket: Confirmed"):
                found.append(f"[{lines[0][:-4]}] {line}")
    return found[:limit]


def context_for(message):
    """The developer message: the text the model reads before this message."""
    context = RULES + "\n\n" + TODAY
    orders = own_orders(message.split(":")[0])                # "Karthik: same as ..." gives "Karthik"
    if orders:
        context += "\nThis customer's last orders, newest first:\n" + "\n".join(orders) + "\n"
    return context


# ---------- layer 5, from "Prompt injection": code has the last word ----------
STOPPED_TODAY = ["Hinjewadi"]                # where no rider goes today
SOLD_OUT_TODAY = ["Gulab Jamun"]             # what the kitchen cannot make today
PRICES = {line.split(":")[0]: int(line.split(": ")[1].split(" ")[0])
          for line in open("menu.txt") if ": " in line and "rupees" in line}


def missing(order):
    """What a cook or a rider would miss on this ticket, or None when the ticket is complete."""
    gaps = []
    if not order.items:
        gaps.append("no dishes")
    if None in [item.quantity for item in order.items]:
        gaps.append("no quantity")
    if order.area is None:
        gaps.append("no area")
    return ", ".join(gaps) or None


def stop_in_code(order):
    """Today's facts, checked by code. Returns why this order must not go to the kitchen, or None."""
    if order.area in STOPPED_TODAY:
        return f"No delivery to {order.area} today."
    for item in order.items:
        if item.dish in SOLD_OUT_TODAY:
            return f"{item.dish} is sold out today."
    return None


def bill(order):
    """The bill in rupees, worked out by code from menu.txt. The bot never writes a price."""
    food = sum(PRICES[item.dish] * item.quantity for item in order.items)
    return food + (0 if food > 300 else 30)    # delivery is free above 300 rupees
