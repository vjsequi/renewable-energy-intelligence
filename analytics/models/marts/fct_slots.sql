select e.*, concat(e.site,'/',cast(e.slot_end as {{ dbt.type_string() }})) as slot_id,
       w.power_mw, w.disputed, w.received_at,
       case when w.power_mw is not null then 1 else 0 end as reported
from {{ source('raw','expected') }} e
left join {{ ref('int_winners') }} w on e.site=w.site and e.slot_end=w.slot_end
