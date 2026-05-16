select
    {{ dbt_utils.generate_surrogate_key(['pr_id']) }}   as pr_key,
    pr_id,
    pr_number,
    title,
    state,
    author_username,
    cast(created_at as date)                            as opened_date,
    cast(merged_at  as date)                            as merged_date,
    cast(closed_at  as date)                            as closed_date,
    case
        when merged_at is not null
        then datediff('day', cast(created_at as date), cast(merged_at as date))
        else null
    end                                                 as days_to_merge,
    case
        when closed_at is not null
        then datediff('day', cast(created_at as date), cast(closed_at as date))
        else null
    end                                                 as days_to_close
from {{ ref('stg_pull_requests') }}
where created_at is not null