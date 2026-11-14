"""Turns a fraud score (0 to 1) into an action.

The cutoffs were chosen on the validation set (21 Mar to 21 Jun 2020),
not on the replay set.
"""

APPROVE = "approve"
ASK_PROOF = "ask_proof"
FLAG = "flag"

PROOF_CUTOFF = 0.30   # scores from here up ask for extra proof
FLAG_CUTOFF = 0.95    # scores from here up are flagged


def decide(score):
    """Return approve, ask_proof or flag for one fraud score."""
    if score >= FLAG_CUTOFF:
        return FLAG
    if score >= PROOF_CUTOFF:
        return ASK_PROOF
    return APPROVE
