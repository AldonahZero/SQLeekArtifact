CREATE TYPE comp4 AS (v text); CREATE VIEW v2 AS SELECT ROW('view comp'::text)::comp4 AS c; SELECT (c)::text FROM v2;
