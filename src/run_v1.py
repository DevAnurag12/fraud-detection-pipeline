"""Version 1: replay payments one by one through the checker and save every verdict."""
import sys
import time
from datetime import datetime, timezone
import pandas as pd
from db import connect, save_verdicts, load_labels
from checker import Checker, warm_start

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000           # how many payments to replay
PER_SECOND = float(sys.argv[2]) if len(sys.argv) > 2 else 20  # replay speed

train = pd.read_csv("data/fraudTrain.csv")
test = pd.read_csv("data/fraudTest.csv")
for d in (train, test):
    d["time"] = pd.to_datetime(d["trans_date_trans_time"])
test = test.sort_values("time", kind="stable").reset_index(drop=True).iloc[:N]

checker = Checker()
warm_start(checker.builder, train, test["time"].iloc[0])

conn = connect()
load_labels(conn, [(r.trans_num, int(r.is_fraud)) for r in test.itertuples()])  # the answer key

batch = []
for r in test.itertuples():
    received = datetime.now(timezone.utc)
    out = checker.check({"cc_num": r.cc_num, "merchant": r.merchant, "category": r.category,
                         "amt": r.amt, "time": r.time})        # the label is NOT passed in
    scored = datetime.now(timezone.utc)
    batch.append((r.trans_num, int(r.cc_num), r.time.to_pydatetime(), float(r.amt),
                  r.merchant, r.category, out["risk_score"], out["verdict"],
                  out["reasons"], received, scored))
    if len(batch) >= 10:
        save_verdicts(conn, batch)
        batch = []
    time.sleep(1 / PER_SECOND)
if batch:
    save_verdicts(conn, batch)
print("done:", N, "payments")