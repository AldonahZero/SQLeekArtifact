CREATE TYPE comp8 AS (a int, b text); SELECT (comp8(1, 'd'))::text ORDER BY 1;
