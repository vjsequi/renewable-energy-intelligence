select station, provider, external_id, name, latitude, longitude
from {{ source("raw","stations") }}
