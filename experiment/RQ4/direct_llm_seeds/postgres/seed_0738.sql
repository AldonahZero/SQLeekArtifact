CREATE TYPE comp8 AS (a int, b text); CREATE VIEW v8 AS SELECT ROW(1,'view')::comp8::text AS t; SELECT textout(t) FROM v8;
