CREATE TYPE my_comp AS (a int, b text); CREATE VIEW my_view AS SELECT (ROW(1, 'abc'))::my_comp::text AS t; SELECT * FROM my_view;
