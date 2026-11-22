import sys
import numpy as np
import pandas as pd
sys.path.append("src")
from features import FeatureBuilder, FEATURE_COLUMNS
from checker import warm_start

train = pd.read_csv("data/fraudTrain.csv")
test = pd.read_csv("data/fraudTest.csv")
for d in (train, test):
    d["time"] = pd.to_datetime(d["trans_date_trans_time"])
test = test.sort_values("time", kind="stable").reset_index(drop=True)

table = pd.read_parquet("data/features.parquet")
table = table[table["part"] == "test"].sort_values("time", kind="stable").reset_index(drop=True)
table = pd.read_parquet("data/features.parquet")
table = table[table["part"] == "test"].sort_values("time", kind="stable").reset_index(drop=True)

print("rows in a different position:", int((test["trans_num"].iloc[:3000].values != table["trans_num"].iloc[:3000].values).sum()))
test = test.set_index("trans_num").loc[table["trans_num"]].reset_index()


fb = FeatureBuilder()
warm_start(fb, train, test["time"].iloc[0])

n = 3000
rows = [fb.process({"cc_num": r.cc_num, "merchant": r.merchant, "category": r.category,
                    "amt": r.amt, "time": r.time}) for r in test.iloc[:n].itertuples()]
live = pd.DataFrame(rows)[FEATURE_COLUMNS]
ref = table.iloc[:n][FEATURE_COLUMNS].reset_index(drop=True)

bad = [c for c in FEATURE_COLUMNS
       if not np.allclose(live[c].astype(float), ref[c].astype(float), rtol=1e-6, atol=1e-6)]
print("columns that differ:", bad if bad else "none")