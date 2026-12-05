CREATE TYPE comp11 AS (a int, b text); SELECT (comp11(1, 'g'))::text FROM generate_series(1,1);
