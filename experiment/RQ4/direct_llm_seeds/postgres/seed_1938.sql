CREATE TYPE comp3 AS (a int, b text); SELECT (comp3(1, 'x'))::text FROM (SELECT 1) AS sub;
