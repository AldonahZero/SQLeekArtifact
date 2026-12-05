CREATE TYPE point3 AS (x int, y int, z int); SELECT (ROW(1, 2, 3)::point3)::text;
