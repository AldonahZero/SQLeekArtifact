CREATE TYPE pair AS (a int, b text); CREATE VIEW pair_view AS SELECT (ROW(1, 'view')::pair)::text AS pair_text; SELECT * FROM pair_view;
