"""Version 2: payments arrive through Kafka; the checker saves every verdict."""
import json
from datetime import datetime, timezone
import pandas as pd
from kafka import KafkaConsumer
from db import connect, save_verdicts
from checker import Checker, warm_start

train = pd.read_csv("data/fraudTrain.csv")
train["time"] = pd.to_datetime(train["trans_date_trans_time"])

checker = Checker()
conn = connect()
consumer = KafkaConsumer("payments", bootstrap_servers="localhost:9092", group_id="fraud-checker",
                         auto_offset_reset="earliest", enable_auto_commit=False,
                         value_deserializer=lambda b: json.loads(b.decode("utf-8")),
                         consumer_timeout_ms=60000)

print("waiting for payments...")
warmed, batch, count = False, [], 0
for msg in consumer:
    p = msg.value
    t = pd.Timestamp(p["time"])
    if not warmed:
        warm_start(checker.builder, train, t)
        warmed = True
    received = datetime.now(timezone.utc)
    out = checker.check({"cc_num": p["cc_num"], "merchant": p["merchant"],
                         "category": p["category"], "amt": p["amt"], "time": t})
    scored = datetime.now(timezone.utc)
    batch.append((p["trans_num"], int(p["cc_num"]), t.to_pydatetime(), float(p["amt"]),
                  p["merchant"], p["category"], out["risk_score"], out["verdict"],
                  out["reasons"], received, scored))
    count += 1
    if len(batch) >= 10:
        save_verdicts(conn, batch)
        consumer.commit()         
        batch = []
if batch:
    save_verdicts(conn, batch)
    consumer.commit()
print("done:", count, "payments")