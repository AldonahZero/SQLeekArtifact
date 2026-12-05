CREATE TYPE seed_comp AS (a int, b text); SELECT (SELECT (ROW(1, 'sub')::seed_comp)::text) AS nested;
