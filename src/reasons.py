"""Plain-language reasons shown next to a flagged payment.

These point to the clues that look unusual for the payment. They are a
simple rule-based explanation, not a readout of the model's inner workings.
"""

RISKY_CATEGORIES = ["shopping_net", "misc_net", "grocery_pos"]


def reasons(f, max_reasons=3):
    """f: dict of one payment's features (as made by features.py).
    Returns a short text listing the unusual clues."""
    found = []
    if f["is_night"]:
        found.append("made at night (10 PM to 4 AM)")
    if f["amt"] >= 250:
        found.append(f"large amount (${f['amt']:,.0f})")
    if f["has_history"] and f["amt_vs_usual"] >= 3:
        found.append(f"{f['amt_vs_usual']:.0f} times this card's usual amount")
    for c in RISKY_CATEGORIES:
        if f.get("cat_" + c):
            found.append(f"higher-risk shop type ({c})")
    if f["has_history"] and f["is_new_merchant"]:
        found.append("first payment to this shop")
    if f["recent_10min"] >= 2:
        found.append(f"{int(f['recent_10min'])} other payments on this card in the last 10 minutes")
    if not found:
        found.append("no single clear clue; several small signals together")
    return "; ".join(found[:max_reasons])
