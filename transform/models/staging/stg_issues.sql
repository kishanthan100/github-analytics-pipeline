select
    raw_data->>'$.id'                               as issue_id,
    raw_data->>'$.number'                           as issue_number,
    raw_data->>'$.title'                            as title,
    raw_data->>'$.state'                            as state,
    raw_data->>'$.user.login'                       as author_username,
    raw_data->>'$.created_at'                       as created_at,
    raw_data->>'$.closed_at'                        as closed_at,
    loaded_at
from {{ source('raw', 'issues') }}