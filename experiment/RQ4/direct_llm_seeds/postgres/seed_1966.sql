CREATE TYPE comp11 AS (j jsonb, t text); SELECT textout(ROW('{"k":1}'::jsonb, 'json')::comp11::text);
