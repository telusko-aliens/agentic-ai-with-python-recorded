# extractor.py: the Smart Data Extractor. One chat message in, one ticket out.
import llm
from layers import MENU_PROMPT, TASK, Order, bill, check_order, context_for, missing, sort, stop_in_code

LAYERS = 5        # how many layers are plugged in: 0, 1, 2, 3, 4 or 5


def read(message):
    """One chat message in, one ticket out. A ticket goes to the kitchen, to a person, or it is stopped."""
    ticket = {"message": message, "to": "kitchen", "note": "nobody read it: the cook gets the chat message"}
    if LAYERS >= 1:                                   # layer 1: sort the pile
        pile = sort(message)
        if pile != "order":
            ticket["to"], ticket["note"] = "person", "not an order: " + pile
            return ticket
        ticket["note"] = "an order, but nobody read it yet"
    if LAYERS >= 2:                                   # layer 2: a form, not free text
        prompt, check = TASK, None
        if LAYERS >= 3:                               # layer 3: the menu, a place to ask, check and try again
            prompt, check = MENU_PROMPT, check_order
        if LAYERS >= 4:                               # layer 4: today's notes and this customer's last orders
            prompt = context_for(message)
        messages = [{"role": "developer", "content": prompt},
                    {"role": "user", "content": message}]
        order = llm.ask_typed(messages, Order, check=check)
        if order is None:
            ticket["to"], ticket["note"] = "person", "3 tries, still wrong"
        elif order.ask_customer:
            ticket["to"], ticket["note"] = "person", "ask: " + order.ask_customer
        else:
            ticket["items"] = {item.dish: item.quantity for item in order.items}
            ticket["area"], ticket["note"] = order.area, ""
            if LAYERS >= 5:                           # layer 5: code has the last word
                gap, stop = missing(order), stop_in_code(order)
                if gap:
                    ticket["to"], ticket["note"] = "person", "not complete: " + gap
                elif stop:
                    ticket["to"], ticket["note"] = "stopped", stop
                else:
                    ticket["bill"] = bill(order)
    return ticket
