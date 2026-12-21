select e.site,e.slot_end from {{ source('raw','expected') }} e
left join {{ ref("bridge_site_weather_station") }} b
    on b.site=e.site and e.slot_start>=b.since and (b.until_at is null or e.slot_start<b.until_at)
group by e.site,e.slot_end having count(b.station)<>1
