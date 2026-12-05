"""Replay payments into Kafka, one at a time. The label is not sent."""
import json
import sys
import time
import pandas as pd
from kafka import KafkaProducer
from db import connect, load_labels

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
PER_SECOND = float(sys.argv[2]) if len(sys.argv) > 2 else 20

test = pd.read_csv("data/fraudTest.csv")
test["time"] = pd.to_datetime(test["trans_date_trans_time"])
test = test.sort_values("time", kind="stable").reset_index(drop=True).iloc[:N]

conn = connect()
load_labels(conn, [(r.trans_num, int(r.is_fraud)) for r in test.itertuples()])  # the answer key

producer = KafkaProducer(bootstrap_servers="localhost:9092",
                         value_serializer=lambda v: json.dumps(v).encode("utf-8"))
for r in test.itertuples():
    producer.send("payments", {"trans_num": r.trans_num, "cc_num": int(r.cc_num),
                               "merchant": r.merchant, "category": r.category,
                               "amt": float(r.amt), "time": r.time.isoformat()})
    time.sleep(1 / PER_SECOND)
producer.flush()
print("sent", N, "payments")