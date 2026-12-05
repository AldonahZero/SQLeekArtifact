CREATE TYPE comp_k AS (t text, j jsonb); SELECT textout(ROW('json', '{"a":1}'::jsonb)::comp_k::text);
