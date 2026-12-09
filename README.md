# Segment-Targeted Email Test: A/B Analysis in SQL and Python

> **Portfolio recreation with synthetic data.** This repo rebuilds the analysis behind an email experiment I designed as a Senior Business Analyst at HSN. No company data is included. The synthetic data is generated to match the test's design and headline rates.

## The business question

Would customers buy more if each segment saw a brand matched to it, instead of the same offer everyone gets?

## Test design

- **Segments:** built from a customer segmentation framework (1x Buyers, Occasional, Avid, Elite). This test used **Occasional** and **Elite**.
- **Sample:** 5,000 Occasional and 1,000 Elite customers **per version**.
- **Control:** a shared control product.
- **Matched:** the control product plus a brand chosen for the segment (Beekman 1802 for Occasional, Clinique for Elite).
- **Success metric:** purchase conversion rate.
- **Analysis:** a two-proportion z-test at the 95% level, plus balance and guardrail checks in SQL.

## Results

| Segment | Control | Matched | Relative lift | p-value | Significant? |
|---|---|---|---|---|---|
| Occasional | 2.64% | 3.48% | +31.8% | 0.015 | Yes |
| Elite | 7.70% | 10.50% | +36.4% | 0.029 | Yes |

**Recommendation:** match the offer to the segment. Both groups converted meaningfully better, and both results held up statistically.

## What's in the repo

- `sql/conversion_by_segment.sql`: conversion rate by segment and version.
- `sql/lift_and_balance_checks.sql`: relative lift, sample balance check, and a guardrail that no customer landed in two versions.
- `analysis.py`: generates the synthetic data, runs the SQL with DuckDB, and computes the z-tests.

## Run it

```bash
pip install -r requirements.txt
python analysis.py
```

## Tools

SQL (Snowflake/DuckDB-compatible) · Python · pandas · SciPy · DuckDB
