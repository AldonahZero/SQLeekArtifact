CREATE TYPE mycomp AS (a int, b text); CREATE VIEW myview AS SELECT (ROW(1, 'x')::mycomp)::text AS t; SELECT textout(t) FROM myview WHERE t IS NOT NULL;
