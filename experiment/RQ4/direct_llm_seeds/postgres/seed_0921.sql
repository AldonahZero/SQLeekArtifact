CREATE TYPE comp10 AS (t text); CREATE VIEW v10 AS SELECT ROW('view value')::comp10::text AS c; SELECT textout(c) FROM v10;
