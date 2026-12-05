CREATE TYPE comp4 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'nested')::comp4 AS c) t1 WHERE EXISTS (SELECT 1 FROM (SELECT 1) t2);
