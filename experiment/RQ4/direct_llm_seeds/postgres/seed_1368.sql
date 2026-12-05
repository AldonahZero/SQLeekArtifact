CREATE TYPE mycomp AS (a int, b text); SELECT textout((mycomp(1, 'x'))::text::text) WHERE EXISTS (SELECT 1);
