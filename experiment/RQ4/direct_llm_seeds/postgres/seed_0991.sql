CREATE TYPE comp_json AS (j jsonb); SELECT textout(ROW('{"a":1}'::jsonb)::comp_json::text);
