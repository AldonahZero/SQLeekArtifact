CREATE TYPE comp AS (n int, s text); CREATE VIEW v AS SELECT (comp(1, 'v'))::text AS c; SELECT c FROM v;
