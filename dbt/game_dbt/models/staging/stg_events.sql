with src as (
    select
        event_id,
        event_time::timestamp as event_time,
        player_id,
        session_id,
        event_type,
        country,
        device,
        experiment_id,
        variant,
        amount,
        properties
    from public.events_raw
)

select * from src
