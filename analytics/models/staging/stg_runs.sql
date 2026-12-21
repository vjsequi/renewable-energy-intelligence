-- One coherent registration, model and issue per run. Retries cannot add parts.
with parts as (
    select distinct * from {{ source("raw","run_parts") }}
), membership as (
    select source,run_id,part
    from parts
    group by source,run_id,part
    having count(distinct content_id)<>1 or count(distinct submission)<>1
), grouped as (
    select source,run_id,count(distinct part) as received,
        min(issued) as issued,min(first_seen) as first_seen,max(available_at) as ready_at,
        (count(distinct registration)=1 and count(distinct site)=1
        and count(distinct model)=1 and count(distinct issued)<=1
        and count(issued) in (0,count(*)) and count(distinct first_seen)=1
        and min(parts)=max(parts) and min(part)=1 and max(part)=max(parts)
        and count(distinct part)=max(parts) and count(distinct submission)=max(parts)
        and count(distinct content_id)=max(parts)
        and max(case when disputed then 1 else 0 end)=0
        and max(available_at)>=max(received_at) and min(received_at)>=min(first_seen)
        and (min(issued) is null or min(issued)<=min(first_seen))) as valid
    from parts group by source,run_id
)
select source,run_id,issued,first_seen,received,coalesce(valid,false) as complete,
    case when valid then ready_at end as available_at
from (
    select g.source,g.run_id,g.issued,g.first_seen,g.received,g.ready_at,
        g.valid and not exists (select 1 from membership m
             where m.source=g.source and m.run_id=g.run_id) as valid
    from grouped g
) checked
