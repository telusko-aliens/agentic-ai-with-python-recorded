# sort_inbox.py: Riya's bot puts each chat message in one of four piles
from llm import ask

# Today's messages at Tiffin Rocket (made up), and the pile Riya wants for each
INBOX = [
    ("where is my food?? ordered 1 hr back", "complaint"),
    ("Can I get 2 Masala Dosa to Baner? Is it very spicy?", "order"),
    ("Do you deliver to Wakad?", "question"),
    ("2 idli plate, 1 filter coffee. Aundh. pls fast anna", "order"),
    ("Paneer Butter Masala came cold and one roti was missing", "complaint"),
    ("How much is the Maharaja Thali?", "question"),
    ("Thank you anna, the biryani was super!", "other"),
    ("Are you hiring delivery boys? I have my own bike", "other"),
    ("Is the Jain Thali without onion and garlic? If yes send 1 to Viman Nagar", "order"),
    ("I ordered Veg Pulao but got Jeera Rice", "complaint"),
    ("Can I pay by UPI?", "question"),
    ("Congrats! You won a Rs 5000 voucher. Reply YES to claim", "other"),
]

VAGUE = "Label the customer message as order, question, complaint or other. Be accurate."

LOUDER = ("Label the customer message as order, question, complaint or other. Be very accurate and careful. "
          "Think it through properly. This is very important for our business.")

CLEAR = """Label the customer message as order, question, complaint or other.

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

PROMPT = VAGUE        # the line we change: VAGUE, LOUDER or CLEAR
EFFORT = "none"       # "none" = no thinking. Try "medium" to let it think first

right = 0
for message, pile in INBOX:
    label = ask([{"role": "developer", "content": PROMPT},
                 {"role": "user", "content": message}], effort=EFFORT).strip()
    if label == pile:
        right += 1
        print(f"right   {label:10} {message}")
    else:
        print(f"WRONG   {label:10} {message}   (Riya wants: {pile})")
print(f"\n{right} of {len(INBOX)} in the right pile")