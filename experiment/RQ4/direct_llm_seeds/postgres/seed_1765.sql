CREATE TYPE mycomp AS (a int, b text); SELECT textout((ROW(1, 'x')::mycomp)::text) FROM (SELECT (ROW(1, 'x')::mycomp)::text AS t) s;
