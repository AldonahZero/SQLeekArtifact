CREATE TYPE comp15 AS (a int, b text); SELECT textout(t) FROM (SELECT ROW(1,'x')::comp15::text AS t) s;
