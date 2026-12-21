-- Separate immutable publications from the selected input evidence.
with sites as (
    select publication, target, kind, evaluated, created, item.value as site_input
    from {{ source("raw","outlook_revisions") }}, lateral json_each(items) item
), hours as (
    select publication, target, kind, evaluated, created,
           site_input->>'site' as site, site_input->'config'->>'tech' as technology,
           site_input->>'evidence' as evidence, site_input->'run'->>'id' as run_id,
           h.value as slot
    from sites, lateral json_each(site_input->'rows') h
)
select publication, target, kind, evaluated, created, site, technology, evidence, run_id,
       (slot->>'start')::timestamptz as hour_start, scenario,
       (slot->>scenario)::decimal(25,12) as mwh, slot->>'reason' as exclusion
from hours cross join (values ('central'),('lower'),('higher')) as cases(scenario)
