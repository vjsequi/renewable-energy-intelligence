-- Never prefilter invalid quality. A withdrawal must interrupt the assessment.
-- Preserve original availability for historical corrections to the same observation.
with radiation_samples as (
    select station,measured,first_seen,radiation,quality,sample_id,revision
    from {{ source("raw","observations") }}
    union all
    select station,measured,first_seen,value as radiation,quality,sample_id,revision
    from {{ ref("stg_weather") }} where variable='radiation' and reason is null
), observations as (
    select distinct *, min(first_seen) over (partition by station, measured) as original_seen
    from radiation_samples
), samples as (
    select s.*, coalesce(c.station,b.station) as station, case when c.station<>b.station then c.revision else b.revision end as assignment, w.measured,
           w.radiation, w.quality, w.sample_id, w.first_seen,
           dense_rank() over (partition by s.slot_id order by w.measured desc, w.revision desc) as recency
    from {{ ref("fct_slots") }} s
    left join {{ ref("bridge_site_weather_station") }} b
      on s.site=b.site and s.slot_start>=b.since and (b.until_at is null or s.slot_start<b.until_at)
    left join {{ ref('int_controls') }} c on c.site=s.site and s.slot_start>=c.since
    and (c.until_at is null or s.slot_start<c.until_at)
    and (c.next_start is null or s.slot_start<c.next_start)
    left join observations w
      on coalesce(c.station,b.station)=w.station and w.measured<=s.slot_end and w.original_seen<=s.assessed_at
    where s.technology='solar'
)
select * from samples where recency=1
