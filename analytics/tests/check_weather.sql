select station,variable,measured,revision
from {{ ref("stg_weather") }} where reason is null
group by station,variable,measured,revision
having count(distinct value)>1 or count(distinct quality)>1
