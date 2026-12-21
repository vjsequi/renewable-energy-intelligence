select b.site, b.station, b.since, b.until_at, b.revision, b.priority
from {{ source('raw','assignments') }} b
join {{ ref('dim_weather_station') }} d on d.station=b.station
where b.priority=1
