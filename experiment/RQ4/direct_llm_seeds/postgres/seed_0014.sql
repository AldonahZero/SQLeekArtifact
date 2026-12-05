CREATE TYPE seed_comp AS (a int, b text); SELECT (ROW(5, 'five')::seed_comp)::text FROM generate_series(1, 3);
