CREATE TYPE comp3 AS (a int, b text); CREATE VIEW comp3_view AS SELECT ROW(1, 'view')::comp3 AS c; SELECT textout((SELECT c::text FROM comp3_view)::text);
