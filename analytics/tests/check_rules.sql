select * from {{ ref('anomaly_rules') }}
where not (min_expected_fraction>0 and min_expected_fraction<=1
    and opening_shortfall_fraction>recovery_shortfall_fraction and recovery_shortfall_fraction>0
    and opening_shortfall_fraction<=1 and consecutive_readings>=2 and opening_readings>=1
    and meter_recovery_readings>=1 and shortfall_recovery_readings>=1
    and min_radiation_range_w_m2>0 and alert_w_m2>0)
