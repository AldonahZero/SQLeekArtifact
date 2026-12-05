CREATE TYPE comp9 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'lateral')::comp9 AS c) t, LATERAL (SELECT 1) l;
