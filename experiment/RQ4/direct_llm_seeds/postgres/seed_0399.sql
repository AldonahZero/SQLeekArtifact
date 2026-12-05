CREATE TYPE comp14 AS (a text, b text); CREATE VIEW v3 AS SELECT ROW('v3a', 'v3b')::comp14 AS c; SELECT textout((SELECT c::text FROM v3)) FROM generate_series(1, 2);
