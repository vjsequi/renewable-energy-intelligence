select site, local_day, sum(power_mw)/12 as energy_mwh,
       sum(reported) as reported, count(*) as expected
from {{ ref("fct_slots") }} group by site, local_day
