select e.site,e.slot_end,e.slot_start,e.local_day,e.rating_mw,coalesce(c.factor,e.factor) as factor,
       e.technology,e.sun_elevation,e.maintenance,e.assessed_at,e.absence_proven,e.processing, concat(e.site,'/',cast(e.slot_end as {{ dbt.type_string() }})) as slot_id,
       w.power_mw, w.disputed, w.received_at,
       case when w.power_mw is not null then 1 else 0 end as reported
from {{ source('raw','expected') }} e
left join {{ ref('int_winners') }} w on e.site=w.site and e.slot_end=w.slot_end
left join {{ ref('int_controls') }} c on c.site=e.site and e.slot_start>=c.since
    and (c.until_at is null or e.slot_start<c.until_at)
    and (c.next_start is null or e.slot_start<c.next_start)
