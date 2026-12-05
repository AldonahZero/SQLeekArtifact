CREATE TYPE comp19 AS (a text); CREATE VIEW v19 AS SELECT ROW('v')::comp19 AS c; SELECT textout((SELECT c::text FROM v19));
