CREATE TYPE t8 AS (j jsonb, t text); SELECT textout(textin(ROW('{"k":"v"}'::jsonb, 'json')::t8::text));
