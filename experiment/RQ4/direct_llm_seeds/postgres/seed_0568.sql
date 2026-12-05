CREATE TYPE pt AS (x int, y int); SELECT textout(ROW(10, 20)::pt::text::text);
