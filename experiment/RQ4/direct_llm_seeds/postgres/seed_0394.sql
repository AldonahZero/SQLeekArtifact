CREATE TYPE comp9 AS (a int, b text); CREATE VIEW v1 AS SELECT ROW(9, 'nine')::comp9 AS c; SELECT textout(c::text) FROM v1;
