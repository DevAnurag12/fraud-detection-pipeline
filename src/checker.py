"""The live checker: takes one payment, returns a verdict."""
import joblib
import pandas as pd
from features import FeatureBuilder, CardHistory, FEATURE_COLUMNS
from decision import decide, APPROVE
from reasons import reasons


def warm_start(builder, train_df, until_time):
    """Give the builder each card's history from the older payments (no scoring)."""
    for card, g in train_df.sort_values("time").groupby("cc_num"):
        h = CardHistory()
        h.count = len(g)
        h.amt_sum = float(g["amt"].sum())
        h.last_time = g["time"].iloc[-1]
        h.merchants = set(g["merchant"])
        recent = g[g["time"] >= until_time - pd.Timedelta(minutes=60)]["time"]
        h.recent_times.extend(recent)
        builder.cards[card] = h


class Checker:
    def __init__(self, model_path="models/fraud_model.joblib"):
        self.model = joblib.load(model_path)
        self.builder = FeatureBuilder()

    def check(self, payment):
        """payment: dict with cc_num, merchant, category, amt, time. Never the label."""
        f = self.builder.process(payment)
        score = float(self.model.predict_proba(pd.DataFrame([f])[FEATURE_COLUMNS])[0, 1])
        verdict = decide(score)
        return {"risk_score": score, "verdict": verdict,
                "reasons": "" if verdict == APPROVE else reasons(f)}