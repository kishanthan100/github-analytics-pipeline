select
    raw_data->>'$.id'                               as pr_id,
    raw_data->>'$.number'                           as pr_number,
    raw_data->>'$.title'                            as title,
    raw_data->>'$.state'                            as state,
    raw_data->>'$.user.login'                       as author_username,
    raw_data->>'$.created_at'                       as created_at,
    raw_data->>'$.closed_at'                        as closed_at,
    raw_data->>'$.merged_at'                        as merged_at,
    loaded_at
from {{ source('raw', 'pull_requests') }}