select *,
       exclusion is null and expected_mw-power_mw>=expected_mw*open_fraction as qualifies,
       exclusion is null and expected_mw-power_mw<expected_mw*recover_fraction as recovering,
       case when exclusion is null and (power_mw=0 or power_mw=rating_mw) then 'lower'
            when exclusion is null then 'standard' end as sensor_confidence
from {{ ref('fct_assessments') }}
