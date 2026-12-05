CREATE TYPE comp13 AS (a int, b text); SELECT (comp13(1, 'i'))::text GROUP BY 1;
