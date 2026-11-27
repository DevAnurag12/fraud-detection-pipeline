import time
import pandas as pd
import psycopg2
import streamlit as st

st.set_page_config(page_title="Live fraud checker", layout="wide")
st.title("Live fraud checker")
st.caption("Payments are replayed from a public simulated card-payment dataset, not real bank data.")

conn = psycopg2.connect(host="localhost", port=5433, dbname="fraud_db",
                        user="fraud_user", password="fraud_pass")


conn.autocommit = True

counts = pd.read_sql("SELECT verdict, COUNT(*) AS n FROM checked_payments GROUP BY verdict", conn)
n = dict(zip(counts["verdict"], counts["n"]))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Payments checked", int(counts["n"].sum()))
c2.metric("Asked for extra proof", int(n.get("ask_proof", 0)))
c3.metric("Flagged", int(n.get("flag", 0)))
delay = pd.read_sql("SELECT AVG(EXTRACT(EPOCH FROM (scored_at - received_at)) * 1000) AS ms "
                    "FROM checked_payments", conn)["ms"][0]
c4.metric("Average checking time (ms)", "-" if pd.isna(delay) else round(float(delay), 1))

st.subheader("Latest flagged payments")
st.dataframe(pd.read_sql(
    "SELECT event_time, amount, merchant, category, ROUND(risk_score::numeric, 3) AS score, reasons "
    "FROM checked_payments WHERE verdict = 'flag' ORDER BY event_time DESC LIMIT 20", conn),
    use_container_width=True)

st.subheader("Flagged payments by hour of day")
by_hour = pd.read_sql("SELECT EXTRACT(HOUR FROM event_time)::int AS hour, COUNT(*) AS flagged "
                      "FROM checked_payments WHERE verdict = 'flag' GROUP BY 1 ORDER BY 1", conn)
if not by_hour.empty:
    st.bar_chart(by_hour.set_index("hour"))

conn.close()
time.sleep(3)
st.rerun()