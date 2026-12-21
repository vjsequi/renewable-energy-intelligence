-- Reconstruct the append-only case timeline from immutable receipt identities.
-- Retrying the rejected body cannot reopen a resolved case.
with rejected as (
    select r.producer, r.submission, r.body_id, r.slot_end, r.rejection, r.detected,
        min(a.attempt_id) as receipt
    from {{ ref('stg_rejections') }} r
    join {{ ref('stg_receipts') }} a
      on a.producer=r.producer and a.submission=r.submission and a.body_id=r.body_id
      and a.received_at=r.detected and a.rejection=r.rejection
    group by r.producer,r.submission,r.body_id,r.slot_end,r.rejection,r.detected
), cases as (
    select *, concat(producer,'/',submission,'/',body_id,'/generation-v1/',rejection) as case_id,
        'payload.power' as item, 'generation-v1' as rule
    from rejected
), candidates as (
    select c.case_id, a.submission as correction,a.original_at,
        row_number() over (partition by c.case_id order by a.original_at,a.submission) as pos
    from cases c
    join {{ ref('stg_receipts') }} a on a.site=c.producer and a.slot_end=c.slot_end
        and a.submission<>c.submission and a.original_at>c.detected and a.rejection is null
    where not exists (
        select 1 from {{ ref('stg_receipts') }} b
        where b.site=a.site and b.slot_end=a.slot_end and b.rejection is null
          and b.original_at=a.original_at and a.power_mw<>b.power_mw
    )
)
select c.*, 'open' as state, detected as changed, cast(null as {{ dbt.type_string() }}) as correction
from cases c
union all
select c.*, 'resolved' as state, a.original_at as changed,a.correction
from cases c join candidates a on c.case_id=a.case_id and a.pos=1
