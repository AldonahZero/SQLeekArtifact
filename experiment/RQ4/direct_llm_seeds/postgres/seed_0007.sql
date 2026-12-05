CREATE TYPE seed_comp AS (x int, y text); SELECT (ROW(1, 'one')::seed_comp)::text, (ROW(2, 'two')::seed_comp)::text;
