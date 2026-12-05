CREATE TYPE comp AS (a int, b text); CREATE VIEW v AS SELECT (ROW(1, 'x')::comp)::text AS t; SELECT t::text FROM v;
