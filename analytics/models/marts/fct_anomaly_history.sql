-- Original decisions, withdrawals and restorations retain distinct revisions.
select site,case_id,detector,effective_at,state,revision,evidence,
       identity as transition_id, supersedes, detected_at, sequence, sensor_confidence, rule_version, open_end
from {{ source("raw","transitions") }}
