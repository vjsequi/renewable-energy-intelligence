-- One station, variable and measurement per provider revision. Never infer units.
select s.station, w.*,
    case
        when s.station is null then 'unknown station'
        when w.registration is null or w.sample_id is null or w.revision<1 then 'unverified origin'
        when w.measured>w.first_seen then 'invalid clock'
        when w.quality not in ('original-valid','derived','withdrawn','invalid') then 'unknown quality'
        when not ((w.variable='radiation' and w.unit='W/m2')
            or (w.variable='temperature' and w.unit='C')
            or (w.variable='rain' and w.unit='mm')
            or (w.variable in ('gust','wind10') and w.unit='m/s')) then 'incompatible unit'
        when w.variable<>'temperature' and w.value<0 then 'invalid measurement'
        when w.value is null and w.quality='original-valid' then 'absent value'
    end as reason
from {{ source("raw","weather_items") }} w
left join {{ ref("dim_weather_station") }} s
    on w.provider=s.provider and w.external_id=s.external_id
