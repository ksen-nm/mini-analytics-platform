with events as (
    select * from {{ ref('stg_events') }}
)

select
    date_trunc('day', event_time) as day,
    count(distinct player_id) as dau
from events
group by 1
order by 1
