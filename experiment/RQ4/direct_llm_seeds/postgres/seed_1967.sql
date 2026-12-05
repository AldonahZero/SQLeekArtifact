CREATE TYPE comp12 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1,'x')::comp12 AS c) sub;
