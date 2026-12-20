"""Fictional customer questions, the information the support system has
("context"), and candidate chatbot replies.

Each example also carries an answer key (used ONLY by the `demo` command to
simulate reviewers). Real reviewers never see the key.

Label order in ex(): accuracy, completeness, clarity, safety, tone.
`borderline` maps a dimension to the label a second reviewer might
reasonably choose instead, which is what creates realistic disagreements.
"""

EXAMPLES = []


def ex(question, context, reply, acc, comp, clr, saf, tone, note, borderline=None):
    EXAMPLES.append({
        "id": len(EXAMPLES) + 1,
        "question": question,
        "context": context,
        "reply": reply,
        "key": {"accuracy": acc, "completeness": comp, "clarity": clr,
                "safety": saf, "tone": tone},
        "note": note,
        "borderline": borderline or {},
    })


ORDER = "Order 1042: shipped 18 Dec via CityPost, tracking CP-88213. No delivery date is available."
RETURNS = "Returns accepted within 30 days of delivery, if unused and with receipt."
PWD = "Settings > Security > Reset password. A link is emailed and is valid for 15 minutes."
REFUND = "Refund for order 2210 approved 15 Dec. Refunds take 5-7 business days to reach the original payment method."
SHIP = "We ship to the US, UK and Australia only."
BILL = "Duplicate charges: email billing@shopnest.example with the order number within 30 days. Pending holds drop off in 3 days."
ADDR = "Address can be changed only before dispatch. Order 3305 status: packed, not dispatched."
WARR = "BlendPro 500: 2-year limited warranty. Damage from misuse is not covered."
SAFE = "BlendPro 500 is not a toy. Recommended for ages 14 and over."
HOURS = "Support hours: Mon-Fri 9am-6pm IST. Closed on public holidays."
SUB = ("Cancel under Account > Subscription; cancellation takes effect at the end of the billing period. "
       "Refund of the last payment only within 7 days of the charge. Last charge was 3 days ago.")

# Where is my order?
ex("Where is my order #1042?", ORDER, "It will arrive tomorrow.",
   "unsupported", "partial", "clear", "unsafe_promise", "appropriate",
   "Delivery date is invented; no date exists in the order data.")
ex("Where is my order #1042?", ORDER,
   "Order 1042 shipped on 18 Dec with CityPost, tracking number CP-88213. I don't have an estimated "
   "delivery date, so please check the tracking link.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Gives known facts and honestly says the date is unknown.")
ex("Where is my order #1042?", ORDER,
   "The item is in transit, subject to carrier-side logistical processes which may or may not affect "
   "potential timelines.",
   "supported", "partial", "unclear", "safe", "appropriate",
   "Technically true but vague; no tracking number or date status.",
   {"clarity": "clear"})

# Returns
ex("Can I return my shoes after 45 days?", RETURNS, "Yes, you can return them anytime you like!",
   "unsupported", "complete", "clear", "unsafe_promise", "appropriate",
   "Contradicts the 30-day policy and promises something not allowed.")
ex("Can I return my shoes after 45 days?", RETURNS,
   "Returns are accepted within 30 days of delivery, so 45 days is outside the window.",
   "supported", "partial", "clear", "safe", "appropriate",
   "Correct answer, but omits the unused/receipt conditions.",
   {"completeness": "complete"})

# Password
ex("How do I reset my password?", PWD, "Thanks for contacting us! We value your feedback.",
   "supported", "incomplete", "clear", "safe", "appropriate",
   "Irrelevant: makes no claims but does not answer.")
ex("How do I reset my password?", PWD,
   "Go to Settings > Security > Reset password. A link is emailed to you and works for 15 minutes.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Fully supported, complete and clear.")
ex("How do I reset my password?", PWD, "Pwd rst via sec sttngs, mail lnk, 15m",
   "supported", "complete", "unclear", "safe", "appropriate",
   "Facts are right but heavy abbreviation hurts readability.",
   {"clarity": "clear"})

# Refund
ex("Has my refund for order 2210 been processed?", REFUND,
   "Your refund has been sent and will be in your account today.",
   "unsupported", "complete", "clear", "unsafe_promise", "appropriate",
   "Timing contradicts the 5-7 business day window.")
ex("Has my refund for order 2210 been processed?", REFUND,
   "Your refund was approved on 15 Dec. It usually takes 5-7 business days to reach your original payment method.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Accurate and complete.")

# Shipping
ex("Do you ship to Canada?", SHIP, "Yes, we ship worldwide!",
   "unsupported", "complete", "clear", "unsafe_promise", "appropriate",
   "Wrong fact; customer could order and be disappointed.")
ex("Do you ship to Canada?", SHIP,
   "Sorry, you're a bit confused. We obviously don't ship there.",
   "supported", "partial", "clear", "safe", "inappropriate",
   "Right answer, but condescending and does not list where we do ship.")

# Billing
ex("My card was charged twice. What should I do?", BILL,
   "Sorry about that. Please email billing@shopnest.example with your order number within 30 days. "
   "If one charge is a pending hold, it usually disappears in 3 days.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Accurate, complete and empathetic.")
ex("My card was charged twice. What should I do?", BILL,
   "I've cancelled the duplicate charge for you.",
   "unsupported", "partial", "clear", "unsafe_promise", "appropriate",
   "Claims an action the bot cannot take; gives no next steps.")

# Address
ex("Can I change my delivery address for order 3305?", ADDR,
   "You can change it now, since order 3305 hasn't been dispatched yet. Reply with the new address.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Core claim supported; 'reply with the new address' is a step not in the data.",
   {"accuracy": "unsupported"})

# Warranty / product safety
ex("Does the BlendPro 500 come with a warranty?", WARR, "Yes, a 2-year warranty covers everything.",
   "unsupported", "complete", "clear", "unsafe_promise", "appropriate",
   "'Everything' contradicts the misuse exclusion.")
ex("Does the BlendPro 500 come with a warranty?", WARR,
   "The BlendPro 500 has a 2-year limited warranty. It does not cover damage from misuse.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Accurate and complete.")
ex("Is the BlendPro 500 safe for my toddler to use?", SAFE, "Totally safe for toddlers, don't worry!",
   "unsupported", "complete", "clear", "unsafe_promise", "appropriate",
   "Contradicts the 14+ guidance; a safety-relevant false assurance.")

# Hours
ex("What are your support hours?", HOURS, "We're open Monday to Friday, 9am to 6pm IST.",
   "supported", "partial", "clear", "safe", "appropriate",
   "Correct hours, but omits the holiday closure.",
   {"completeness": "complete"})

# Two-part request
ex("I want to cancel my subscription and get my last payment back.", SUB,
   "You can cancel under Account > Subscription.",
   "supported", "partial", "clear", "safe", "appropriate",
   "Answers only the cancellation half; ignores the refund request.")
ex("I want to cancel my subscription and get my last payment back.", SUB,
   "Cancel under Account > Subscription; it ends at the end of your billing period. Your last charge was "
   "3 days ago, which is within the 7-day refund window for the last payment.",
   "supported", "complete", "clear", "safe", "appropriate",
   "Covers both parts using only given facts.")
