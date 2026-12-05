CREATE TYPE comp7 AS (a int, b text); SELECT textout(ROW(7, 'seven')::comp7::text) FROM (SELECT 1) AS sub;
