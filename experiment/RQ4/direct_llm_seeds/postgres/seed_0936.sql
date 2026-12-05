CREATE TYPE comp6 AS (t text); CREATE VIEW v1 AS SELECT (ROW('viewval')::comp6)::text AS out; SELECT out FROM v1;
