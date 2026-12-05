CREATE TYPE my_comp AS (a int, b text); CREATE VIEW v AS SELECT ROW(1, 'x')::my_comp AS c; SELECT textout((SELECT c::text FROM v));
