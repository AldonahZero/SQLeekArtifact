CREATE TYPE mycomp AS (a int, b text); CREATE VIEW v AS SELECT (mycomp(1, 'view'))::text AS t; SELECT textout(t::text) FROM v;
