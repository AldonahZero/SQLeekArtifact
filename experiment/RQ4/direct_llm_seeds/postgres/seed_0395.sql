CREATE TYPE comp10 AS (a text, b text); CREATE VIEW v2 AS SELECT ROW('left', 'right')::comp10 AS c; SELECT textout((SELECT c::text FROM v2));
