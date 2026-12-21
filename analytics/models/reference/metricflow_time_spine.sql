select distinct local_day as date_day from {{ source('raw','expected') }}
