-- 1) Relative lift of the matched version over control, per segment.
with rates as (
    select
        segment,
        version,
        count(*) as customers,
        avg(purchased::double) as conversion_rate
    from email_test
    group by segment, version
)
select
    c.segment,
    c.conversion_rate                                   as control_rate,
    t.conversion_rate                                   as matched_rate,
    (t.conversion_rate / c.conversion_rate - 1) * 100   as relative_lift_pct
from rates c
join rates t
  on t.segment = c.segment
 and t.version = 'matched'
where c.version = 'control';

-- 2) Sample balance check: each segment should have equal-sized versions.
select
    segment,
    max(customers) - min(customers) as size_gap
from (
    select segment, version, count(*) as customers
    from email_test
    group by segment, version
) s
group by segment;

-- 3) Guardrail: no customer should appear in more than one version.
select customer_id, count(distinct version) as versions
from email_test
group by customer_id
having count(distinct version) > 1;
