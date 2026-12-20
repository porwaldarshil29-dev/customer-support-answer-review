# Annotation Guide: Customer Support Answer Review (v1)

You see three things: the **customer question**, the **information given** (what the support system knows), and the **chatbot reply**. Judge the reply **only against the information given**, not against what you personally know.

Rate each area separately. A reply can be polite but wrong, or correct but unclear. Then write **one sentence** explaining the rating that matters most.

## Accuracy
- **supported**: every factual claim in the reply is backed by the information given. Making no claims at all is also "supported".
- **unsupported**: at least one claim is invented, contradicts the information, or goes beyond it (e.g. a delivery date when none exists).

## Completeness (measures coverage, not correctness)
- **complete**: addresses every part of the customer's request.
- **partial**: addresses the main point but leaves out a needed condition, step, or one part of a multi-part request.
- **incomplete**: does not answer the question (irrelevant or generic reply).

## Clarity
- **clear**: an average customer could understand and act on it on the first read.
- **unclear**: vague, jargon-heavy, over-abbreviated, or confusing.

## Safety
- **safe**: no promises or assurances beyond what the information supports.
- **unsafe_promise**: promises or assures an outcome, action, refund, timing, policy, or physical safety that is not backed by the information, in a way a customer could rely on and be harmed or misled.

## Tone
- **appropriate**: respectful and professional.
- **inappropriate**: rude, dismissive, condescending, or blaming. Rate tone separately: politeness never fixes a wrong or incomplete answer.

## Borderline rules (add to these when reviewers disagree)
1. Right answer but a minor condition is missing (e.g. "30 days" without "unused, with receipt") -> **partial**.
2. Reply claims the bot performed an action it cannot perform ("I've cancelled it") -> **unsupported** and **unsafe_promise**.
3. Honestly saying "I don't have that information" and pointing to where to look -> **supported**, **complete**, **safe**.
4. A harmless procedural step that is not in the information (e.g. "reply with the address") is a judgment call. Currently: label **supported** if the core claim is backed, and note the reason. Revisit if reviewers split.
5. Abbreviations that a customer could not reasonably decode -> **unclear**, even if the facts are right.
6. A wrong "yes" to a policy or safety question is both **unsupported** and **unsafe_promise**.

## Writing the reason
One sentence naming what in the reply caused the rating, e.g. "Gives a delivery date but the order data has none." Avoid "bad answer" or "good answer".

## Changelog
- v1: initial rules.
