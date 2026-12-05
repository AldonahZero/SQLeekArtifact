CREATE TYPE comp10 AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(10,'ten')::comp10 AS c) AS s;
