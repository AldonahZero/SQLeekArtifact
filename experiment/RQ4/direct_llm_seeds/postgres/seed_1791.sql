CREATE TYPE comp11 AS (a int, b text); CREATE VIEW v1 AS SELECT ROW(1,'view')::comp11 AS c; SELECT textout(textin(c::text)) FROM v1;
