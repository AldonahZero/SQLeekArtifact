CREATE TYPE comp10 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'window')::comp10 AS c) t1 JOIN (SELECT 1) t2 ON true;
