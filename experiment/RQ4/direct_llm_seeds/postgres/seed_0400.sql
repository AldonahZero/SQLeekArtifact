CREATE TYPE comp15 AS (a int, b text); SELECT textout(ROW(15, 'fifteen')::comp15::text) FROM (SELECT ROW(15, 'fifteen')::comp15 AS c) AS s WHERE textout(s.c::text) IS NOT NULL;
