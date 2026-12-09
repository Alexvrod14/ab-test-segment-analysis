-- Conversion rate by segment and test version.
-- Works in Snowflake, DuckDB, or Postgres with a table shaped like email_test.
select
    segment,
    version,
    count(*)                         as customers,
    sum(purchased)                   as purchasers,
    sum(purchased) * 1.0 / count(*)  as conversion_rate
from email_test
group by segment, version
order by segment, version;
