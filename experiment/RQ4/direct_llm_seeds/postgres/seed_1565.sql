CREATE TYPE comp_json AS (j jsonb); SELECT textout(ROW('{"k":"v"}'::jsonb)::comp_json::text);
