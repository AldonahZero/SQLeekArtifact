CREATE TYPE comp13 AS (a int, b text); CREATE VIEW v13 AS SELECT ROW(1, 'view')::comp13 AS c; SELECT textout(c::text) FROM v13;
