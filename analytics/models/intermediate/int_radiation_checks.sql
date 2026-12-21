with paired as (
    select *, lag(measured) over w as prior_time,
           lag(radiation) over w as prior_radiation,
           lag(quality) over w as prior_quality,
           lag(sun_elevation) over w as prior_elevation
    from {{ ref("int_site_weather") }}
    window w as (partition by site, station, assignment order by slot_end)
)
select *, case when quality='original-valid' and prior_quality='original-valid'
    and sun_elevation>0 and prior_elevation>0
    and measured={{ dbt.dateadd('minute',10,'prior_time') }}
    then abs(radiation-prior_radiation) end as delta_w_m2
from paired
