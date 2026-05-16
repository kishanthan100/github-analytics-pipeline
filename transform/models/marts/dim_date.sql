with date_spine as (
    select
        cast(committed_at as date) as date_day
    from {{ ref('stg_commits') }}
    where committed_at is not null

    union

    select cast(created_at as date)
    from {{ ref('stg_pull_requests') }}
    where created_at is not null

    union

    select cast(created_at as date)
    from {{ ref('stg_issues') }}
    where created_at is not null
)

select distinct
    strftime(date_day, '%Y%m%d')            as date_id,
    date_day,
    year(date_day)                          as year,
    month(date_day)                         as month,
    day(date_day)                           as day,
    dayofweek(date_day)                     as day_of_week,
    dayname(date_day)                       as day_name,
    weekofyear(date_day)                    as week_number,
    quarter(date_day)                       as quarter
from date_spine