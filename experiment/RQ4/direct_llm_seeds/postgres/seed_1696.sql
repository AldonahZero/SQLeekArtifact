CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(8, 'eight')::comp::text) FROM (SELECT 1) AS s;
