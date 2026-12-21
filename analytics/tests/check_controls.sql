select c.site, c.revision from {{ ref("int_controls") }} c
left join {{ ref("dim_weather_station") }} s on s.station=c.station
where s.station is null or c.factor<=0 or c.factor>1
   or (c.until_at is not null and (c.until_at<=c.since or c.until_at>c.next_start))
   or c.min_expected_fraction<=0 or c.min_expected_fraction>1
   or c.opening_shortfall_fraction<=c.recovery_shortfall_fraction
   or c.recovery_shortfall_fraction<=0 or c.opening_shortfall_fraction>1
   or c.consecutive_readings<2 or c.meter_recovery_readings<1
   or c.shortfall_recovery_readings<1 or c.opening_readings<1
   or c.min_radiation_range_w_m2<=0 or c.alert_w_m2<=0
