CREATE TYPE comp8 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp8::text) FROM (SELECT 1) AS sub;
