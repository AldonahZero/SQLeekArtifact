CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT c::text FROM (SELECT ROW(5, 'v')::mycomp AS c) s));
