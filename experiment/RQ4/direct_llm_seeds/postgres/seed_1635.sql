CREATE TYPE comp5 AS (a int, b text); CREATE VIEW v1 AS SELECT ROW(4,'v')::comp5::text AS t; SELECT textout(t::text) FROM v1;
