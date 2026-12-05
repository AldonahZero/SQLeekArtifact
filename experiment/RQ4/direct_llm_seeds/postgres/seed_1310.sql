CREATE TYPE my_comp AS (a int, b text); SELECT (ROW(1, 'abc'))::my_comp::text FROM (SELECT 1) AS sub;
