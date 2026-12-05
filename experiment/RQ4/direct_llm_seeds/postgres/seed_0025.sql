CREATE TYPE seed_comp AS (a int, b text); CREATE VIEW seed_view AS SELECT (ROW(1, 'v')::seed_comp)::text AS t; SELECT t FROM seed_view WHERE t IS NOT NULL;
