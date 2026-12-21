-- Append-only transition log. Publishing or re-reading a summary cannot add a transition.
select distinct site,case_id,detector,effective_at,state,revision,evidence
from {{ source("raw","transitions") }}
