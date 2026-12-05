CREATE TYPE mycomp AS (a int, b text); CREATE VIEW v AS SELECT ROW(4, 'w')::mycomp AS c; SELECT textout(c::text) FROM v;
