CREATE TYPE comp11 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'group by')::comp11 AS c) t GROUP BY c;
