CREATE TYPE comp9 AS (a int, b text); SELECT (comp9(1, 'e'))::text LIMIT 1;
