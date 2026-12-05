CREATE TYPE mycomp AS (a int, b text); CREATE VIEW v AS SELECT ROW(3, 'view')::mycomp AS c; SELECT textout(c::text) FROM v;
