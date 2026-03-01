with events as (
    select * from {{ ref('stg_events') }}
),

session_bounds as (
    select
        player_id,
        session_id,
        min(event_time) as session_start,
        max(event_time) as session_end,
        count(*) as events_in_session
    from events
    where session_id is not null
    group by 1,2
)

select * from session_bounds
