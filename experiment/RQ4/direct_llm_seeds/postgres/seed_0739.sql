CREATE TYPE comp9 AS (a text); CREATE VIEW v9 AS SELECT ROW('nested view')::comp9 AS c; SELECT textout(c::text) FROM v9;
