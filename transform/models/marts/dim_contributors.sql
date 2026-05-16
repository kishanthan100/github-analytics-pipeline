select distinct
    {{ dbt_utils.generate_surrogate_key(['author_email']) }} as contributor_id,
    author_name,
    author_email,
    author_username
from (
    select
        author_name,
        author_email,
        null as author_username
    from {{ ref('stg_commits') }}
    where author_email is not null

    union

    select
        null  as author_name,
        null  as author_email,
        author_username
    from {{ ref('stg_pull_requests') }}
    where author_username is not null

    union

    select
        null  as author_name,
        null  as author_email,
        author_username
    from {{ ref('stg_issues') }}
    where author_username is not null
)