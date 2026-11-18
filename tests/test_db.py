import sys
from datetime import datetime, timezone
sys.path.append("src")
from db import connect, save_verdicts

conn = connect()
now = datetime.now(timezone.utc)
save_verdicts(conn, [("test-1", 123, datetime(2020, 1, 1, 12, 0), 10.5, "shop", "home",
                      0.01, "approve", "", now, now)])
with conn.cursor() as cur:
    cur.execute("SELECT payment_id, verdict FROM checked_payments WHERE payment_id = 'test-1'")
    print(cur.fetchall())
    cur.execute("DELETE FROM checked_payments WHERE payment_id = 'test-1'")
conn.commit()
print("database test passed")