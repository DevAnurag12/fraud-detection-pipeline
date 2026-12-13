"""Version 3: Spark Structured Streaming reads payments from Kafka; the checker saves every verdict."""
import os
import sys
from datetime import datetime, timezone
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, LongType, DoubleType
from db import connect, save_verdicts
from checker import Checker, warm_start

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
ONCE = len(sys.argv) > 1 and sys.argv[1] == "once"     

train = pd.read_csv("data/fraudTrain.csv")
train["time"] = pd.to_datetime(train["trans_date_trans_time"])
checker = Checker()
state = {"warmed": False}

schema = StructType([
    StructField("trans_num", StringType()), StructField("cc_num", LongType()),
    StructField("merchant", StringType()), StructField("category", StringType()),
    StructField("amt", DoubleType()), StructField("time", StringType()),
])


def process_batch(batch_df, batch_id):
    rows = batch_df.orderBy("offset").collect()          
    if not rows:
        return
    out_rows = []
    for r in rows:
        t = pd.Timestamp(r["time"])
        if not state["warmed"]:
            warm_start(checker.builder, train, t)
            state["warmed"] = True
        received = datetime.now(timezone.utc)
        out = checker.check({"cc_num": r["cc_num"], "merchant": r["merchant"],
                             "category": r["category"], "amt": r["amt"], "time": t})
        scored = datetime.now(timezone.utc)
        out_rows.append((r["trans_num"], int(r["cc_num"]), t.to_pydatetime(), float(r["amt"]),
                         r["merchant"], r["category"], out["risk_score"], out["verdict"],
                         out["reasons"], received, scored))
    conn = connect()
    save_verdicts(conn, out_rows)                         # safe to repeat: duplicates are ignored
    conn.close()
    print(f"batch {batch_id}: {len(rows)} payments saved", flush=True)


spark = (SparkSession.builder.master("local[2]").appName("fraud-checker")
         .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3")
         .config("spark.sql.shuffle.partitions", "1")
         .getOrCreate())
spark.sparkContext.setLogLevel("WARN")

stream = (spark.readStream.format("kafka")
          .option("kafka.bootstrap.servers", BOOTSTRAP)
          .option("subscribe", "payments")
          .option("startingOffsets", "earliest")
          .option("maxOffsetsPerTrigger", 200)
          .load())

parsed = (stream.select(F.col("offset"),
                        F.from_json(F.col("value").cast("string"), schema).alias("p"))
          .select("offset", "p.*"))

writer = (parsed.writeStream.foreachBatch(process_batch)
          .option("checkpointLocation", "/tmp/spark-checkpoints/v3"))
writer = writer.trigger(availableNow=True) if ONCE else writer.trigger(processingTime="3 seconds")
writer.start().awaitTermination()