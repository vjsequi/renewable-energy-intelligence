-- Keep decimal comparison inputs separate from display values.
with settings as (
    select s.*, coalesce(c.revision,r.version) as rule_version, coalesce(c.opening_readings,r.opening_readings) as opening_readings, coalesce(c.shortfall_recovery_readings,r.shortfall_recovery_readings) as shortfall_recovery_readings,
           coalesce(c.consecutive_readings,r.consecutive_readings) as consecutive_readings, coalesce(c.min_radiation_range_w_m2,r.min_radiation_range_w_m2) as min_radiation_range_w_m2, coalesce(c.meter_recovery_readings,r.meter_recovery_readings) as meter_recovery_readings,
           coalesce(c.opening_shortfall_fraction,cast(r.opening_shortfall_fraction as decimal(12,9))) as open_fraction,
           coalesce(c.recovery_shortfall_fraction,cast(r.recovery_shortfall_fraction as decimal(12,9))) as recover_fraction,
           rating_mw * coalesce(c.min_expected_fraction,cast(r.min_expected_fraction as decimal(12,9))) as minimum_mw,
           cast(rating_mw as decimal(19,5)) * s.factor * radiation * 0.001 as uncapped_mw,
           coalesce(delta_w_m2>=coalesce(c.alert_w_m2,r.alert_w_m2),false) as suspicious
    from {{ ref('int_radiation_checks') }} s
    join {{ ref('anomaly_rules') }} r on s.technology=r.technology
        and s.slot_start>=cast(r.since as timestamp)
        and (r.until is null or s.slot_start<cast(r.until as timestamp))
    left join {{ ref('int_controls') }} c on c.site=s.site and s.slot_start>=c.since
    and (c.until_at is null or s.slot_start<c.until_at)
    and (c.next_start is null or s.slot_start<c.next_start)
), benchmark as (
    select *, case when radiation is not null then least(rating_mw,uncapped_mw) end as expected_mw
    from settings
)
select *,
    case when maintenance then 'maintenance'
         when disputed then 'delayed'
         when power_mw is null and processing then 'processing'
         when power_mw is null and assessed_at<{{ dbt.dateadd('minute',2,'slot_end') }} then 'awaiting'
         when power_mw is null and absence_proven then 'missing'
         when power_mw is null then 'delayed'
         when measured is null or radiation is null or radiation<0 or quality is null
              or quality<>'original-valid' then 'invalid'
         when assessed_at>{{ dbt.dateadd('minute',15,'measured') }} then 'outdated'
         when sun_elevation is null then 'unknown_daylight'
         when sun_elevation<=0 then 'night'
         when expected_mw<minimum_mw then 'low_light'
    end as exclusion
from benchmark
