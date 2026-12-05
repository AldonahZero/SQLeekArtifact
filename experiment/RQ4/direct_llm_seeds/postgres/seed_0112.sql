CREATE TYPE comp7 AS (x int, y text); CREATE VIEW v7 AS SELECT (ROW(9, 'view')::comp7)::text AS t; SELECT textout(t::textin) FROM v7;
