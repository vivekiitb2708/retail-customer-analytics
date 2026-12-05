import sqlite3
import unittest
from pathlib import Path

SQL = (Path(__file__).parent / "sql/rfm.sql").read_text()


class RFMTests(unittest.TestCase):
    def test_as_of_and_refunds(self):
        with sqlite3.connect(":memory:") as db:
            db.row_factory = sqlite3.Row
            db.execute("CREATE TABLE order_lines(customer_id,order_id,event_date,quantity,price_cents,status)")
            db.executemany("INSERT INTO order_lines VALUES(?,?,?,?,?,?)", [
                (1,10,"2025-01-03",2,100,"completed"),
                (1,10,"2025-01-03",1,100,"completed"),
                (1,10,"2025-01-05",-1,100,"completed"),
                (1,11,"2025-01-08",1,200,"completed"),
                (1,12,"2025-02-01",1,999,"completed"),
                (1,13,"2025-01-09",1,999,"cancelled"),
                (2,14,"2025-01-04",-1,100,"completed"),
                (3,15,"2024-12-01",1,100,"completed")])
            rows = [dict(r) for r in db.execute(SQL,dict(as_of="2025-01-10",window_start="2025-01-01"))]
            self.assertEqual(rows,[dict(customer_id=1,recency_days=2,frequency=2,monetary_cents=400)])

    def test_empty(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE order_lines(customer_id,order_id,event_date,quantity,price_cents,status)")
            self.assertEqual(list(db.execute(SQL,dict(as_of="2025-01-10",window_start="2025-01-01"))),[])
