"""Segment-targeted email test: did matching a brand to each segment lift purchases?

Portfolio recreation using synthetic data built to match the shape of a real test
I ran: 5,000 Occasional and 1,000 Elite customers per version, a shared control
product, and a brand matched to each segment. Analyzed with a two-proportion z-test.
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

# (segment, version, customers, purchasers)
DESIGN = [
    ("Occasional", "control", 5000, 132),   # shared control product only
    ("Occasional", "matched", 5000, 174),   # control product + matched brand
    ("Elite", "control", 1000, 77),
    ("Elite", "matched", 1000, 105),
]


def make_data(seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows, cid = [], 1
    for segment, version, n, buyers in DESIGN:
        purchased = np.zeros(n, dtype=int)
        purchased[rng.choice(n, buyers, replace=False)] = 1
        for p in purchased:
            rows.append((cid, segment, version, int(p)))
            cid += 1
    return pd.DataFrame(rows, columns=["customer_id", "segment", "version", "purchased"])


def two_prop_ztest(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    return z, 2 * (1 - norm.cdf(abs(z)))


def run():
    df = make_data()
    df.to_csv(OUT / "synthetic_email_test.csv", index=False)

    # Same summary the SQL file produces, run here with DuckDB so the repo is self-contained.
    con = duckdb.connect()
    con.register("email_test", df)
    summary = con.execute((HERE / "sql" / "conversion_by_segment.sql").read_text()).df()
    print(summary.to_string(index=False))

    rows = []
    for segment, g in summary.groupby("segment"):
        c = g[g.version == "control"].iloc[0]
        t = g[g.version == "matched"].iloc[0]
        z, p = two_prop_ztest(c.purchasers, c.customers, t.purchasers, t.customers)
        lift = (t.conversion_rate / c.conversion_rate - 1) * 100
        rows.append({"segment": segment, "control_rate_pct": round(c.conversion_rate * 100, 2),
                     "matched_rate_pct": round(t.conversion_rate * 100, 2),
                     "relative_lift_pct": round(lift, 1), "z": round(z, 2), "p_value": round(p, 3),
                     "significant_at_95": p < 0.05})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "results.csv", index=False)
    print()
    print(res.to_string(index=False))


if __name__ == "__main__":
    run()
