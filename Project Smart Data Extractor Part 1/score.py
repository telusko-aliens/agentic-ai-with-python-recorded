# score.py: the scorer. It sends the whole rush through extractor.read() and counts what ends as Riya wants.
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import llm
from extractor import LAYERS, read
from rush import HOLD, RUSH

DATA = "kitchen_data.js"       # kitchen.html reads this file
# US dollars for 1 million tokens of gpt-6-luna: fresh input, input from the cache, output
PRICE_IN, PRICE_CACHED, PRICE_OUT = 0.10, 0.01, 0.50


def as_wanted(ticket, want):
    """Does this ticket end the way Riya wants?"""
    if want == HOLD:
        return ticket["to"] != "kitchen"                 # held: a person takes over, or code stopped it
    return ticket["to"] == "kitchen" and (ticket.get("items"), ticket.get("area")) == want


def words(ticket):
    """The ticket in one line."""
    if "items" not in ticket:
        return ticket["to"] + ": " + ticket["note"]
    dishes = ", ".join(f"{quantity} x {dish}" for dish, quantity in ticket["items"].items()) or "NO DISHES"
    line = f"{ticket['to']}: {dishes} to {ticket['area'] or 'NO AREA'}"
    return line + (" (" + ticket["note"] + ")" if ticket["note"] else "")


def last_run():
    """What the last run wrote: the old scores for the stairs, and which messages were right."""
    try:
        text = open(DATA, encoding="utf-8").read()
        return json.loads(text[text.index("{"):text.rindex("}") + 1])
    except (OSError, ValueError):
        return {"stairs": {}, "tickets": []}


def save(state):
    for attempt in range(5):
        try:
            with open(DATA, "w", encoding="utf-8") as file:
                file.write("window.KITCHEN = " + json.dumps(state) + ";\n")
            return
        except OSError:                  # the browser is reading the file this very moment: try again
            time.sleep(0.1)


def cost():
    """Calls, tokens and US cents of this run, from the record that llm.py keeps."""
    tokens_in = sum(call["tokens in"] for call in llm.LOG)
    cached = sum(call["from cache"] for call in llm.LOG)
    tokens_out = sum(call["tokens out"] for call in llm.LOG)
    fresh = tokens_in - cached
    dollars = (fresh * PRICE_IN + cached * PRICE_CACHED + tokens_out * PRICE_OUT) / 1_000_000
    return {"calls": len(llm.LOG), "tokens in": tokens_in, "from cache": cached, "tokens out": tokens_out,
            "cents": round(100 * dollars, 2)}


def read_one(number):
    return number, read(RUSH[number][0])


old = last_run()
# which messages were right in the last run that finished (a run that stopped half way hands its list on)
was_right = {t["message"]: t["right"] for t in old["tickets"]} if old.get("done") else old.get("was", {})
state = {"layers": LAYERS, "done": False, "stairs": old["stairs"], "was": was_right, "seconds": 0, "cost": cost(),
         "tickets": [{"message": message, "to": "waiting", "note": ""} for message, want, why in RUSH]}
save(state)
print(f"Layers plugged in: {LAYERS} of 5. Reading {len(RUSH)} messages", end="", flush=True)
start = time.time()
with ThreadPoolExecutor(max_workers=8) as pool:          # 8 messages at a time, like 8 people reading the pile
    for job in as_completed([pool.submit(read_one, number) for number in range(len(RUSH))]):
        try:
            number, ticket = job.result()
        except Exception as error:                       # no key, no network, or too many calls at once
            text = re.sub(r"sk-\S+", "sk-(hidden)", str(error))[:160]      # never print a key
            print(f"\nStopped by an error: {type(error).__name__}: {text}")
            print("A RateLimitError? In this file, change max_workers=8 to max_workers=2 and run again.")
            raise SystemExit(1)
        message, want, why = RUSH[number]
        ticket.update(right=as_wanted(ticket, want), layers=LAYERS, why=why,
                      want="HOLD" if want == HOLD else {"items": want[0], "area": want[1]})
        state["tickets"][number] = ticket
        state.update(seconds=round(time.time() - start, 1), cost=cost())
        save(state)                                      # the kitchen screen shows each ticket as it comes
        print(".", end="", flush=True)

tickets = state["tickets"]
score = sum(ticket["right"] for ticket in tickets)
state["stairs"][str(LAYERS)] = score
state["done"] = True
save(state)
print(f" done in {state['seconds']:.0f} seconds, {state['cost']['calls']} calls to the model.\n")

nobody = [t for t in tickets if not t["right"] and t["to"] == "kitchen" and "items" not in t]
for note in sorted({t["note"] for t in nobody}):
    print(f" x  {sum(t['note'] == note for t in nobody)} messages: {note}")
for number, ticket in enumerate(tickets, start=1):
    if not ticket["right"] and ticket not in nobody:
        want = "HOLD" if ticket["want"] == "HOLD" else "cook it"
        print(f" x  {number:>2} {ticket['message'][:58]}")
        print(f"       Riya: {want} ({ticket['why']})")
        print(f"       got:  {words(ticket)[:100]}")

print(f"\n{score} of {len(tickets)} as Riya wants.")
if was_right:
    name = lambda ticket: ticket["message"].split(":")[0]
    fixed = [name(t) for t in tickets if t["right"] and was_right.get(t["message"]) is False]
    broke = [name(t) for t in tickets if not t["right"] and was_right.get(t["message"])]
    names = ": " + ", ".join(broke) if broke else ""
    print(f"Since the last run: {len(fixed)} fixed, {len(broke)} broke{names}.")
print(f"This run cost about {state['cost']['cents']} US cents.")
print("The tickets are on the kitchen screen: kitchen.html")
