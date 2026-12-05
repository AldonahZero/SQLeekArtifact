CREATE TYPE comp4 AS (a int, b text); SELECT (comp4(1, 'y'))::text WHERE EXISTS (SELECT 1);
