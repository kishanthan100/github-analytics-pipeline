select
    {{ dbt_utils.generate_surrogate_key(['issue_id']) }} as issue_key,
    issue_id,
    issue_number,
    title,
    state,
    author_username,
    cast(created_at as date)                             as opened_date,
    cast(closed_at  as date)                             as closed_date,
    case
        when closed_at is not null
        then datediff('day', cast(created_at as date), cast(closed_at as date))
        else null
    end                                                  as days_to_resolve,
    case
        when closed_at is not null then 'resolved'
        else 'open'
    end                                                  as resolution_status
from {{ ref('stg_issues') }}
where created_at is not null