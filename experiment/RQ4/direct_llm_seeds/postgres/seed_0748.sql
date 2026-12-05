CREATE TYPE comp18 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp18::text) FROM (SELECT ROW(1,'x')::comp18 AS c) AS s WHERE textout(c::text) LIKE '%x%';
