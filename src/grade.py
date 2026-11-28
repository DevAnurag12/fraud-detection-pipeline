import pandas as pd
import psycopg2

conn = psycopg2.connect(host="localhost", port=5433, dbname="fraud_db",
                        user="fraud_user", password="fraud_pass")
conn.autocommit = True
df = pd.read_sql("SELECT c.verdict, l.is_fraud, "
                 "EXTRACT(EPOCH FROM (c.scored_at - c.received_at)) * 1000 AS ms "
                 "FROM checked_payments c JOIN true_labels l USING (payment_id)", conn)

print(pd.crosstab(df["verdict"], df["is_fraud"]))
fraud, honest = df[df["is_fraud"] == 1], df[df["is_fraud"] == 0]
print("payments graded:", len(df), "| fraud among them:", len(fraud))
print("fraud caught (flag or ask_proof):", round((fraud["verdict"] != "approve").mean() * 100, 1), "%")
print("fraud flagged outright:", round((fraud["verdict"] == "flag").mean() * 100, 1), "%")
print("honest payments flagged:", round((honest["verdict"] == "flag").mean() * 100, 2), "%")
print("honest payments asked for proof:", round((honest["verdict"] == "ask_proof").mean() * 100, 2), "%")
print("median checking time (ms):", round(df["ms"].median(), 1), "| 95th percentile:", round(df["ms"].quantile(0.95), 1))