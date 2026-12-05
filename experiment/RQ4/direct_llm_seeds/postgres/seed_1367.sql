CREATE TYPE mycomp AS (a int, b text); SELECT textout((mycomp(n, 'val' || n))::text::text) FROM generate_series(1, 3) AS n;
