CREATE TYPE comp11 AS (t text); SELECT textout(textin((SELECT ROW(t)::comp11::text FROM (SELECT 'inner'::text AS t) s)));
