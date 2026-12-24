# check_orders.py: Riya checks every order before it goes to the kitchen
from pydantic import BaseModel

from llm import ask_typed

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
    return " ".join(problems) or None


def show(order):
    """The order on one line: the dishes, then every other field except the time."""
    dishes = ", ".join(f"{item.quantity} x {item.dish}" for item in order.items) or "NO DISHES"
    rest = order.model_dump(exclude={"items", "time"})
    return dishes + " | " + " | ".join(f"{name}: {value}" for name, value in rest.items())


# Six chat messages from today's "order" pile at Tiffin Rocket (made up)
MESSAGES = [
    "2 Masala Dosa and 1 Filter Coffee to Aundh by 8 pm pls",
    "2 idli and a coffee, Baner, 9 am tomorrow",
    "2 idli plate, 1 filter coffee. Aundh. pls fast anna",
    "1 paneer pizza to Aundh",
    "2 biryani, Kothrud, 9 pm",
    "Wakad, 2 butter naan 1 dal makhani, 8:30 pm",
]

PROMPT = ("Turn the customer's message into an order for the kitchen.\n\n"
          + MENU_LINES + "\n\n"
          "If a dish is not on the menu, if the customer could mean more than one dish "
          "on the menu, or if we do not deliver to the area, do not guess. "
          "Write a short question for the customer in ask_customer. "
          "If nothing needs asking, ask_customer is null.")

for message in MESSAGES:
    print(message)
    messages = [{"role": "developer", "content": PROMPT},
                {"role": "user", "content": message}]
    order = ask_typed(messages, Order, check=check_order)
    print("   ", show(order) if order else "3 tries, still wrong: a person takes over")