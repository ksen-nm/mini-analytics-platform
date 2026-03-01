with events as (
    select * from {{ ref('stg_events') }}
),

assignments as (
    select
        player_id,
        experiment_id,
        variant,
        min(event_time) as assigned_at
    from events
    where experiment_id is not null
      and variant is not null
    group by 1,2,3
),

purchases as (
    select
        player_id,
        event_time,
        coalesce(amount, 0) as amount
    from events
    where event_type = 'purchase'
),

post_assignment_purchases as (
    select
        a.experiment_id,
        a.variant,
        a.player_id,
        sum(p.amount) as revenue,
        case when sum(p.amount) > 0 then 1 else 0 end as converted
    from assignments a
    left join purchases p
      on p.player_id = a.player_id
     and p.event_time >= a.assigned_at
    group by 1,2,3
)

select
    experiment_id,
    variant,
    count(*) as players,
    sum(converted) as converters,
    round(100.0 * sum(converted) / nullif(count(*),0), 2) as conversion_pct,
    round(avg(revenue), 2) as avg_revenue_per_player,
    round(sum(revenue), 2) as total_revenue
from post_assignment_purchases
group by 1,2
order by 1,2
