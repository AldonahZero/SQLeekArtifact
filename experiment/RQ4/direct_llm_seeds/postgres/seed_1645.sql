CREATE TYPE comp11 AS (a int, b text); CREATE VIEW v2 AS SELECT ROW(9,'nested')::comp11 AS c; SELECT textout((c::text)::text) FROM v2;
