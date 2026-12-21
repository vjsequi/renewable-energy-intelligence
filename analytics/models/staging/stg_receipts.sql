-- The broker can redeliver the same immutable attempt. A retry is a distinct attempt.
with attempts as (
    select distinct * from {{ source('raw','attempts') }}
), ordered as (
    select *, min(received_at) over (partition by producer, submission) as original_at
    from attempts
), originals as (
    select producer, submission, min(body_id) as original_body, count(distinct body_id) as variants
    from ordered where received_at=original_at group by producer, submission
)
select o.*, case
    when variants<>1 then 'ambiguous identity'
    when body_id<>original_body then 'mutated submission'
    when o.producer<>o.site or e.site is null then 'invalid site or slot'
    when schema_version not in (1,2) then 'unknown schema'
    when power is null or power<0 or power>e.rating_mw * (case when schema_version=2 then 1000 else 1 end)
        then 'invalid power'
    end as rejection,
    case when schema_version=2 then power*0.001 else power end as power_mw
from ordered o
join originals u on o.producer=u.producer and o.submission=u.submission
left join {{ source('raw','expected') }} e on o.slot_end=e.slot_end and o.site=e.site
