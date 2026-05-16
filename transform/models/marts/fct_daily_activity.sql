with commits as (
    select
        cast(committed_at as date)          as activity_date,
        author_email                        as identifier,
        'commit'                            as activity_type,
        count(*)                            as activity_count
    from {{ ref('stg_commits') }}
    where committed_at is not null
    group by 1, 2, 3
),

prs as (
    select
        cast(created_at as date)            as activity_date,
        author_username                     as identifier,
        'pull_request'                      as activity_type,
        count(*)                            as activity_count
    from {{ ref('stg_pull_requests') }}
    where created_at is not null
    group by 1, 2, 3
),

issues as (
    select
        cast(created_at as date)            as activity_date,
        author_username                     as identifier,
        'issue'                             as activity_type,
        count(*)                            as activity_count
    from {{ ref('stg_issues') }}
    where created_at is not null
    group by 1, 2, 3
),

combined as (
    select * from commits
    union all
    select * from prs
    union all
    select * from issues
)

select
    {{ dbt_utils.generate_surrogate_key(['activity_date', 'identifier', 'activity_type']) }} as activity_id,
    strftime(activity_date, '%Y%m%d')       as date_id,
    activity_date,
    identifier,
    activity_type,
    activity_count
from combined