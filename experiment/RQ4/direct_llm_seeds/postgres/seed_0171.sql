CREATE TYPE comp12 AS (a text); CREATE VIEW v12 AS SELECT (ROW('viewed')::comp12)::text AS t; SELECT textout(t) FROM v12;
