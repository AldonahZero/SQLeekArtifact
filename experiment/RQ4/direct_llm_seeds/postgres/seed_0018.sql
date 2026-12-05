CREATE TYPE seed_comp AS (id int, val text); CREATE VIEW seed_view AS SELECT (ROW(10, 'ten')::seed_comp)::text AS t; SELECT length(t) FROM seed_view;
