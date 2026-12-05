CREATE TYPE comp11 AS (s text); CREATE VIEW v2 AS SELECT (ROW('from view')::comp11)::text AS t; SELECT textout(t::textin) FROM v2;
