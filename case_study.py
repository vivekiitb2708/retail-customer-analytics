"""Rank products by refund exposure and compare with unit refund rates."""
from main import ROOT, generate

with generate() as db:
    rows = db.execute("""
        SELECT sku,
            SUM(CASE WHEN quantity > 0 THEN quantity ELSE 0 END) AS units_sold,
            SUM(CASE WHEN quantity < 0 THEN -quantity ELSE 0 END) AS units_refunded,
            SUM(CASE WHEN quantity < 0 THEN -quantity * price_cents ELSE 0 END) AS refund_cents
        FROM order_lines WHERE status = 'completed'
        GROUP BY sku ORDER BY refund_cents DESC, sku
    """).fetchall()
    assert all(0 <= returned <= sold for _, sold, returned, _ in rows)
    assert sum(row[3] for row in rows) == db.execute(
        "SELECT -SUM(quantity * price_cents) FROM order_lines "
        "WHERE quantity < 0 AND status = 'completed'"
    ).fetchone()[0]

lines = ["# Refund exposure by product", "",
         "Which products should an analyst investigate first?", "",
         "| SKU | Units sold | Units refunded | Unit refund rate | Refund value |",
         "|---|---:|---:|---:|---:|"]
lines += [f"| {sku} | {sold:,} | {returned:,} | {returned / sold:.1%} | ${cents / 100:,.2f} |"
          for sku, sold, returned, cents in rows[:5]]
lines += ["", "Refund value prioritizes financial exposure. Unit refund rate supplies "
          "context when sales volumes differ. In real operations, check return reasons, "
          "sample sizes and purchase cohorts before acting. Returns after the simulated "
          "observation window are missing, which can depress measured rates."]
report = "\n".join(lines) + "\n"
(ROOT / "reports" / "CASE_STUDY.md").write_text(report, encoding="utf-8")
print(report)
