CREATE TYPE mycomp AS (a int, b text); SELECT textout((ROW(1, 'x')::mycomp)::text) FROM (SELECT 1) s WHERE (SELECT count(*) FROM (SELECT 1) t) > 0;
