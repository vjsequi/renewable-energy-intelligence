-- Never prefilter invalid quality. A withdrawal must interrupt the assessment.
-- Preserve original availability for historical corrections to the same observation.
with observations as (
    select distinct *, min(first_seen) over (partition by station, measured) as original_seen
    from {{ source("raw","observations") }}
), samples as (
    select s.*, b.station, b.revision as assignment, w.measured,
           w.radiation, w.quality, w.sample_id, w.first_seen,
           dense_rank() over (partition by s.slot_id order by w.measured desc, w.revision desc) as recency
    from {{ ref("fct_slots") }} s
    left join {{ ref("bridge_site_weather_station") }} b
      on s.site=b.site and s.slot_start>=b.since and (b.until_at is null or s.slot_start<b.until_at)
    left join observations w
      on b.station=w.station and w.measured<=s.slot_end and w.original_seen<=s.assessed_at
    where s.technology='solar'
)
select * from samples where recency=1
