CREATE TYPE comp14 AS (a text, b int); CREATE VIEW v14 AS SELECT ROW('view', 2)::comp14 AS c; SELECT textout((SELECT c::text FROM v14));
