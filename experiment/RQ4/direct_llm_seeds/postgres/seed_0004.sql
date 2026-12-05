CREATE TYPE seed_comp AS (a int, b text); CREATE VIEW seed_view AS SELECT (ROW(7, 'viewed')::seed_comp)::text AS t; SELECT t FROM seed_view;
