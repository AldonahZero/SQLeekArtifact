CREATE TYPE comp6 AS (j jsonb, t text); SELECT textout(ROW('{"k":1}'::jsonb, 'json')::comp6::text);
