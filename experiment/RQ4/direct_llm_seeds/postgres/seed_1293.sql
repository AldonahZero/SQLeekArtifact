CREATE TYPE comp AS (x int, y text); CREATE VIEW v AS SELECT ROW(1, 'one')::comp AS c; SELECT textout(textin((SELECT c::text FROM v)));
