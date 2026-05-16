select
    raw_data->>'$.sha'                              as commit_id,
    raw_data->>'$.commit.message'                   as message,
    raw_data->>'$.commit.author.name'               as author_name,
    raw_data->>'$.commit.author.email'              as author_email,
    raw_data->>'$.commit.author.date'               as committed_at,
    raw_data->>'$.html_url'                         as commit_url,
    loaded_at
from {{ source('raw', 'commits') }}