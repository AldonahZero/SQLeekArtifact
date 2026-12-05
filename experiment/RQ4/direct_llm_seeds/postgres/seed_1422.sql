CREATE TYPE comp11 AS (a int, b text); SELECT textout(t) FROM (SELECT ROW(1, 'nested')::comp11::text AS t) AS q;
