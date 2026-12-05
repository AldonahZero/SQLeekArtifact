CREATE TYPE mycomp AS (a int, b text); SELECT textout((mycomp(1, 'x'))::text::text) UNION ALL SELECT textout((mycomp(2, 'y'))::text::text);
