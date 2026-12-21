select s.slot_id from {{ ref("fct_slots") }} s
left join {{ ref("fct_assessments") }} a on a.slot_id=s.slot_id
where s.technology='solar'
group by s.slot_id having count(a.slot_id)<>1
