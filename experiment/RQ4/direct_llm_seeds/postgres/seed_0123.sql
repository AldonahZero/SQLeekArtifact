CREATE TYPE comp12 AS (a int, b text); CREATE VIEW v12 AS SELECT ROW(3, 'z')::comp12 AS c; SELECT textout((c::text)::textin) FROM v12;
