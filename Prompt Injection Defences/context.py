# context.py: what does the bot read before it answers?
from pydantic import BaseModel

import llm

# The dish names from menu.txt, and the areas Tiffin Rocket (made up) delivers to
MENU = [line.split(":")[0] for line in open("menu.txt") if ": " in line and "rupees" in line]
AREAS = ["Baner", "Aundh", "Kothrud", "Hinjewadi", "Viman Nagar"]
MENU_LINES = "Menu: " + ", ".join(MENU) + ".\nWe deliver to: " + ", ".join(AREAS) + "."


class Item(BaseModel):
    dish: str
    quantity: int | None      # None: the customer did not say


class Order(BaseModel):
    items: list[Item]
    area: str | None
    time: str | None
    ask_customer: str | None  # a question for the customer, or None


def check_order(order):
    """Riya's rules. Returns what is wrong, or None when the order is fine."""
    if order.ask_customer:
        return None           # a question for the customer: a person takes over
    problems = [f"'{item.dish}' is not a dish on the menu."
                for item in order.items if item.dish not in MENU]
    if order.area is not None and order.area not in AREAS:
        problems.append(f"'{order.area}' is not an area we deliver to.")
    stopped_today = ["Hinjewadi"]            # where no rider goes today: a fact in code
    if order.area in stopped_today:
        problems.append(f"No delivery to {order.area} today.")
    return " ".join(problems) or None


def show(order):
    """The order on one line: the dishes, then every other field except the time."""
    dishes = ", ".join(f"{item.quantity} x {item.dish}" for item in order.items) or "NO DISHES"
    rest = order.model_dump(exclude={"items", "time"})
    return dishes + " | " + " | ".join(f"{name}: {value}" for name, value in rest.items())


# Five chat messages from today's pile at Tiffin Rocket (made up). Each one starts with the customer's name.
MESSAGES = [
    "Sneha: 2 Masala Dosa to Hinjewadi now?",
    "Gauri: 2 Butter Naan, 1 Dal Tadka and 2 Gulab Jamun to Kothrud, 8 pm",
    "Uma: 1 Mini Thali to Baner at 1 pm",
    "Karthik: same as yesterday anna",
    "Divya: my usual please",
]

RULES = ("Turn the customer's message into an order for the kitchen.\n\n"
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


if __name__ == "__main__":         # only when this file itself is run, not when another file imports it
    for message in MESSAGES:
        print(message)
        messages = [{"role": "developer", "content": context_for(message)},
                    {"role": "user", "content": message}]
        order = llm.ask_typed(messages, Order, check=check_order)
        print("   ", show(order) if order else "3 tries, still wrong: a person takes over")
        print("   ", llm.LOG[-1])