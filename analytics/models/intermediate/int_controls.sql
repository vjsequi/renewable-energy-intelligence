-- A new reviewed version closes its predecessor. The slot start selects the bundle.
with changes as (
    select *, lead(since) over (partition by site order by since) as next_start
    from {{ source("raw","releases") }}
)
select * from changes
