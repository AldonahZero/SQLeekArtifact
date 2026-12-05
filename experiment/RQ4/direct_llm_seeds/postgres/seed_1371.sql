CREATE TYPE mycomp AS (a int, b text); SELECT textout((mycomp(1, 'x'))::text::text) FROM (SELECT 1) s;
