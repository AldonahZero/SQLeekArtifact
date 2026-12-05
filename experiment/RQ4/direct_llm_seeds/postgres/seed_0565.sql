CREATE TYPE emp2 AS (id int, name text); CREATE VIEW emp_view AS SELECT ROW(102, 'Bob')::emp2 AS e; SELECT textout((SELECT e::text FROM emp_view)::text);
