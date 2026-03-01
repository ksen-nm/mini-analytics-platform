with events as (
    select * from {{ ref('stg_events') }}
),

first_seen as (
    select
        player_id,
        min(date_trunc('day', event_time)) as cohort_day
    from events
    group by 1
),

activity as (
    select
        player_id,
        date_trunc('day', event_time) as active_day
    from events
    group by 1,2
),

joined as (
    select
        f.player_id,
        f.cohort_day,
        a.active_day,
        (a.active_day - f.cohort_day) as day_offset
    from first_seen f
    join activity a using (player_id)
)

select
    cohort_day,
    count(distinct player_id) as cohort_size,
    count(distinct case when day_offset = interval '1 day' then player_id end) as retained_d1,
    count(distinct case when day_offset = interval '7 day' then player_id end) as retained_d7,
    round(
        100.0 * count(distinct case when day_offset = interval '1 day' then player_id end)
        / nullif(count(distinct player_id), 0)
    , 2) as d1_retention_pct,
    round(
        100.0 * count(distinct case when day_offset = interval '7 day' then player_id end)
        / nullif(count(distinct player_id), 0)
    , 2) as d7_retention_pct
from joined
group by 1
order by 1
