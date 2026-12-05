CREATE TYPE mycomp AS (a int, b text); CREATE VIEW v AS SELECT ROW(11, 'v2')::mycomp AS c; SELECT textout((SELECT c::text FROM v));
