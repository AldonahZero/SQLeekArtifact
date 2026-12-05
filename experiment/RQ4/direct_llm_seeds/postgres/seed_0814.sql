CREATE TYPE json_type AS (j jsonb); SELECT textout(ROW('{"key": "value"}'::jsonb)::json_type::text);
