CREATE TYPE comp14 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp14::text) WHERE EXISTS (SELECT 1 FROM (SELECT 1) AS s);
