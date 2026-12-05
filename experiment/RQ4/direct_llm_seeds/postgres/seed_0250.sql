CREATE TYPE comp15 AS (a int, b text); SELECT textout(ROW(1, 'outer')::comp15::text) FROM (SELECT 1) AS sub;
