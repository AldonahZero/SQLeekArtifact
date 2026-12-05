CREATE TYPE mycomp AS (a int, b text); CREATE VIEW v AS SELECT ROW(7,'view')::mycomp AS c; SELECT textout(textin(c::text)) FROM v;
