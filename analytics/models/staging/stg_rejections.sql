select distinct producer, submission, body_id, slot_end, rejection,
    min(received_at) over (partition by producer, submission, body_id) as detected
from {{ ref('stg_receipts') }} where rejection is not null
