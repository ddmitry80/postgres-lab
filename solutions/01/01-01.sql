-- 01-01: Критические срабатывания по активным виртуальным машинам

select i.vm_id, hostname, count(a.alert_id) as critical_cnt, max(fired_at) as last_critical_ts
from vm_instances i
left join vm_alerts a on i.vm_id = a.vm_id and severity = 'critical' and cast(fired_at as date) = '2026-11-10'
where 1=1
  and state = 'running'
group by i.vm_id
order by critical_cnt desc, vm_id
