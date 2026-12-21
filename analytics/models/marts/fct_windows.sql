-- The offline adapter binds one immutable, site-scoped UTC hour grid per query.
-- Generate starts from the horizon, never from the presence of measurements.
with inputs as (
    select payload->>'comparison' as comparison, payload->>'site' as site,
           payload->>'run' as run_id, payload->>'evidence' as evidence,
           (payload->>'first')::timestamp as first_hour,
           (payload->>'until')::timestamp as horizon_end,
           payload->'hours' as hours
    from {{ source("raw","wind_inputs") }}
), starts as (
    select *, first_hour + i * interval '1 hour' as start_at, i
    from inputs cross join range(46) as slots(i)
    where first_hour + (i+3) * interval '1 hour' <= horizon_end
), inspections as (
    select comparison,site,run_id,evidence,start_at,
           start_at + j * interval '1 hour' as checked_at,
           hours->(i+j) as sample
    from starts cross join range(3) as offsets(j)
), measures as (
    select * from inspections cross join (
        values (1,'wind10',8.0,'m/s'), (2,'gust',12.0,'m/s'), (3,'rain',0.5,'mm')
    ) as rules(ordinal,variable,threshold,unit)
), checks as (
    select *, (sample->>variable)::decimal(32,16) as reading,
           threshold-reading as margin,
           case when reading is null then coalesce(sample->>(variable || '_gap'),'missing') end as reason
    from measures
), windows as (
    select comparison,site,run_id,evidence,start_at,
           case when count(reading)<9 then 'Unknown'
                when countif(margin<0)>0 then 'Failed'
                else 'Candidate' end as status,
           max(reading) filter (variable='gust') as peak_gust,
           min(margin) filter (variable='wind10') as wind_margin,
           min(margin) filter (variable='gust') as gust_margin,
           min(margin) filter (variable='rain') as rain_margin,
           list(struct_pack(hour_at:=checked_at, variable:=variable, unit:=unit,
                reading:=reading, threshold:=threshold, margin:=margin, reason:=reason,
                breached:=coalesce(margin<0,false)) order by checked_at,ordinal) as reasons
    from checks
    group by comparison,site,run_id,evidence,start_at
)
select *, case when status='Candidate' then
    row_number() over (partition by comparison,status order by peak_gust,start_at,site)
    end as candidate_rank
from windows
