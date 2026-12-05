CREATE TYPE comp15 AS (a int, b text); SELECT textout(textin(c::text)) FROM (SELECT ROW(5,'lateral')::comp15 AS c) s, LATERAL (SELECT 1) l;
