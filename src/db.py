"""Small helper for talking to the PostgreSQL register."""
import os
import psycopg2
from psycopg2.extras import execute_values

DB_SETTINGS = dict(host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "5433")),
                   dbname="fraud_db", user="fraud_user", password="fraud_pass")


def connect():
    return psycopg2.connect(**DB_SETTINGS)

                                                                
INSERT_VERDICTS = """
INSERT INTO checked_payments
 (payment_id, card_id, event_time, amount, merchant, category,
  risk_score, verdict, reasons, received_at, scored_at)
VALUES %s
ON CONFLICT (payment_id) DO NOTHING
"""


def save_verdicts(conn, rows):
    """rows: a list of tuples in the column order above."""
    with conn.cursor() as cur:
        execute_values(cur, INSERT_VERDICTS, rows)
    conn.commit()


def load_labels(conn, rows):
    """rows: a list of (payment_id, is_fraud). The answer key, kept in its own table."""
    with conn.cursor() as cur:
        execute_values(cur, "INSERT INTO true_labels (payment_id, is_fraud) VALUES %s "
                            "ON CONFLICT (payment_id) DO NOTHING", rows)
    conn.commit()