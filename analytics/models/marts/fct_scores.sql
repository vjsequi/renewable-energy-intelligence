-- One row per distinct scope, day and evidence revision. Keep both denominators.
with pairs as (
    select evidence, group_id, target,
           pair->>'forecast' as forecast_ref, pair->>'actual' as actual_ref,
           pair->>'persistence' as baseline_ref, (pair->>'baseline_day')::date as baseline_day,
           (pair->>'forecast_mwh')::decimal(25,12) as frozen_mwh,
           (pair->>'actual_mwh')::decimal(25,12) as actual_mwh,
           (pair->>'baseline_mwh')::decimal(25,12) as baseline_mwh,
           pair->>'exclusion' as exclusion,
           pair->>'comparison_exclusion' as comparison_exclusion
    from {{ source("raw","score_revisions") }}
)
select *, case when exclusion is null then frozen_mwh-actual_mwh end as error_mwh,
       case when comparison_exclusion is null then baseline_mwh-actual_mwh end as baseline_error_mwh,
       case when comparison_exclusion is null then frozen_mwh-actual_mwh end as common_error_mwh
from pairs
