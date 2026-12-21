with distinct_reports as (
    select distinct site, slot_end, original_at, submission, power_mw
    from {{ ref('stg_receipts') }} where rejection is null
), ranked as (
    select *, dense_rank() over (partition by site,slot_end order by original_at desc) as precedence_rank
    from distinct_reports
)
select site, slot_end, max(original_at) as received_at,
    count(distinct power_mw)>1 as disputed,
    case when count(distinct power_mw)=1 then min(power_mw) end as power_mw
from ranked where precedence_rank=1 group by site, slot_end
