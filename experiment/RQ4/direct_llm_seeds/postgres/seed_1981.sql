CREATE TYPE json_type AS (data json); SELECT (ROW('{"key": "value"}'::json)::json_type)::text;
